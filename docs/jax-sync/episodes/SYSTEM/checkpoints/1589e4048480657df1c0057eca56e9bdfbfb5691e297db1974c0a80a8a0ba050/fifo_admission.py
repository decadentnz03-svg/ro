#!/usr/bin/env python3
"""Optional same-host Linux FIFO admission for future bounded Blender chunks.

Never initialize on a live production queue; never replace the original flock.
Synthetic tests do not qualify production render quality or RAM performance.
"""
import argparse
import contextlib
from datetime import datetime, timezone
import fcntl
import json
import math
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time
import uuid


class Blocked(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise Blocked(message)


def host_identity():
    # Same host/boot alone is not enough: separate PID namespaces can hide a
    # live waiter. Verify /proc is mounted for our own PID view, then pin it.
    require(os.readlink("/proc/self")==str(os.getpid()),"inconsistent kernel/proc PID view")
    return {"uid":os.getuid(),"host":os.uname().nodename,
            "pid_namespace":os.readlink("/proc/self/ns/pid"),
            "boot_id":Path("/proc/sys/kernel/random/boot_id").read_text().strip()}


def proc_identity(pid):
    """Return exact Linux process birth identity, None for absent/dead. Fail on ambiguity."""
    require(type(pid) is int and pid>0,"invalid PID")
    folder=Path("/proc")/str(pid)
    try:
        raw=(folder/"stat").read_text()
        fields=raw[raw.rfind(")")+2:].split()
        require(len(fields)>19,"unreadable process stat")
        status=(folder/"status").read_text()
        uid_line=next(x for x in status.splitlines() if x.startswith("Uid:"))
        uid=int(uid_line.split()[1])
        # Recheck starttime around the separate UID read (PID reuse race).
        again=(folder/"stat").read_text()
        f2=again[again.rfind(")")+2:].split()
        require(len(f2)>19,"unreadable process stat")
        if fields[19]!=f2[19]:
            raise Blocked("process identity changed while reading; retry inspection")
        if f2[0] in ("Z","X","x"):
            return None
        return {"pid":pid,"start_ticks":int(f2[19]),"uid":uid}
    except FileNotFoundError:
        # A hidden or transient proc entry must NOT authorize deletion. Ask
        # the current kernel PID namespace for a pidfd; it sends no signal.
        # Missing capability or any ambiguous visibility is fail-closed.
        require(hasattr(os,"pidfd_open"),"cannot prove absent PID; preserve ticket")
        try:
            fd=os.pidfd_open(pid,0)
        except ProcessLookupError:
            return None
        except OSError as exc:
            raise Blocked("cannot prove absent PID; preserve ticket") from exc
        else:
            os.close(fd)
            raise Blocked("PID still exists or was reused during proc read; preserve ticket and inspect")


def safe_regular(path):
    s=path.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid(),"not an owned regular file")
    return s


def checked_open(path, expected=None):
    before=safe_regular(path)
    fd=os.open(path,os.O_RDWR|os.O_NOFOLLOW)
    try:
        after=os.fstat(fd)
        require(stat.S_ISREG(after.st_mode) and after.st_uid==os.getuid()
                and (before.st_dev,before.st_ino)==(after.st_dev,after.st_ino),
                "lock identity changed during open")
        if expected is not None:
            require([after.st_dev,after.st_ino]==expected,"original heavy lock inode changed")
        return fd
    except BaseException:
        os.close(fd);raise


def safe_dir(path):
    s=path.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid==os.getuid() and not s.st_mode&0o077,
            "queue directory must be owner-only, non-symlink")


def json_read(path):
    safe_regular(path)
    return json.loads(path.read_text())


def utc():
    return datetime.now(timezone.utc).isoformat()


def receipt_new(path,value):
    """Private actual execution receipt; never replace a prior receipt."""
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"w") as f:
        json.dump(value,f,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())


def write_atomic(path,value):
    t=path.with_name(".pending-"+uuid.uuid4().hex)
    try:
        fd=os.open(t,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,"w") as f:
            json.dump(value,f,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
        os.replace(t,path)
    finally:
        if t.exists():t.unlink()


def init_queue(lock,folder,confirm):
    """Coordinator only after all legacy waiters/holders drained."""
    require(confirm,"coordinator must explicitly confirm all old waiters and active holders drained")
    fd=checked_open(lock)
    try:
        try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise Blocked("original heavy lock busy; no transition")
        # This verifies no active holder NOW; cannot detect all old polling waiters.
        # Confirm-drained is a real coordinator precondition, not asserted by file.
        folder.mkdir(mode=0o700)
        safe_dir(folder)
        (folder/"tickets").mkdir(mode=0o700)
        (folder/"history").mkdir(mode=0o700)
        (folder/"attempted").mkdir(mode=0o700)
        g=os.open(folder/"guard.lock",os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600);os.close(g)
        ss=os.fstat(fd)
        write_atomic(folder/"queue.json",{"schema":"jax-fifo/1",**host_identity(),
                    "lock_identity":[ss.st_dev,ss.st_ino]})
        write_atomic(folder/"counter.json",{"next":1})
    finally:os.close(fd)


class Queue:
    def __init__(self,lock,folder):
        self.lock=Path(lock);self.folder=Path(folder)
        safe_dir(self.folder);safe_dir(self.folder/"tickets");safe_dir(self.folder/"history");safe_dir(self.folder/"attempted")
        self.meta=json_read(self.folder/"queue.json")
        require(self.meta.get("schema")=="jax-fifo/1" and
                all(self.meta.get(k)==v for k,v in host_identity().items()),
                "queue belongs to another host/boot/owner; no stale cleanup on ambiguous identity")
        fd=checked_open(self.lock,self.meta["lock_identity"]);os.close(fd)
        self.me=proc_identity(os.getpid())
        require(self.me and self.me["uid"]==self.meta["uid"],"cannot establish current process owner/birth")

    @contextlib.contextmanager
    def guard(self):
        fd=checked_open(self.folder/"guard.lock")
        try:
            fcntl.flock(fd,fcntl.LOCK_EX)
            yield
        finally:os.close(fd)

    def tickets(self):
        """Guard required. Never silently ignore malformed active tickets."""
        rows=[]
        for p in (self.folder/"tickets").iterdir():
            if re.fullmatch(r"\.pending-[0-9a-f]{32}",p.name):
                safe_regular(p);continue # preserve a crash-orphan temporary write
            m=re.fullmatch(r"(\d{20})-([0-9a-f]{32})\.json",p.name)
            require(m is not None,"unknown active ticket file; stop and inspect")
            row=json_read(p)
            require(row.get("sequence")==int(m[1]) and row.get("nonce")==m[2] and
                    row.get("uid")==self.meta["uid"] and row.get("boot_id")==self.meta["boot_id"] and
                    row.get("host")==self.meta["host"] and row.get("pid_namespace")==self.meta["pid_namespace"] and re.fullmatch(r"[0-9a-f]{64}",row.get("batch_key","")),
                    "ticket identity invalid; preserve queue")
            rows.append((p,row))
        require(len({r["sequence"] for _,r in rows})==len(rows),"duplicate ticket sequence")
        return sorted(rows,key=lambda pair:pair[1]["sequence"])

    def is_live(self,row):
        actual=proc_identity(row["pid"])
        if actual is None:return False
        if actual["start_ticks"]!=row["start_ticks"]:return False # proven PID reuse
        require(actual["uid"]==row["uid"],"same-birth process owner changed; do not remove")
        return True

    def retire(self,path,row,reason):
        """Guard required. Writable only for exact own ticket or verified dead ticket."""
        require(json_read(path)==row,"ticket changed")
        if reason=="dead":
            require(not self.is_live(row),"live ticket cannot be reaped")
        else:
            require(all(row[k]==self.me[k] for k in ("pid","start_ticks","uid")),"cannot cancel another process's ticket")
        dst=self.folder/"history"/(path.stem+"."+reason+".json")
        require(not dst.exists(),"ticket history collision")
        os.rename(path,dst)

    def prune(self):
        # No age/timeout permits removal of someone else's live waiter.
        for p,r in self.tickets():
            if not self.is_live(r):self.retire(p,r,"dead")
        return self.tickets()

    def enqueue(self,batch_key):
        require(re.fullmatch(r"[0-9a-f]{64}",batch_key) is not None,"batch-key must be exact 64-hex identity")
        with self.guard():
            rows=self.prune()
            marker=self.folder/"attempted"/(batch_key+".json")
            if marker.exists() or marker.is_symlink():
                # Durable one-attempt admission: never rerun a previously
                # admitted batch automatically, even if wrapper died.
                json_read(marker)
                raise Blocked("batch key already attempted; reconcile actual native receipts/missing frames before new key")
            require(not any(all(r[k]==self.me[k] for k in ("pid","start_ticks","uid"))
                            or r["batch_key"]==batch_key for _,r in rows),
                    "duplicate live process or same batch already admitted/queued")
            n=json_read(self.folder/"counter.json")["next"]
            require(type(n) is int and 1<=n<10**20 and all(r["sequence"]<n for _,r in rows),
                    "counter invalid; preserve queue")
            write_atomic(self.folder/"counter.json",{"next":n+1})
            nonce=uuid.uuid4().hex
            p=self.folder/"tickets"/f"{n:020d}-{nonce}.json"
            row={**self.me,"sequence":n,"nonce":nonce,"batch_key":batch_key,
                 "host":self.meta["host"],"boot_id":self.meta["boot_id"],"pid_namespace":self.meta["pid_namespace"],"queued_epoch":time.time()}
            require(not p.exists(),"ticket collision")
            write_atomic(p,row)
            return p,row

    def mark_attempt(self,batch_key,sequence):
        """Before spawning a direct child, retain a durable never-overwritten attempt marker."""
        with self.guard():
            matches=[r for _,r in self.tickets() if r["batch_key"]==batch_key and r["sequence"]==sequence]
            require(len(matches)==1 and all(matches[0][k]==self.me[k] for k in ("pid","start_ticks","uid")),
                    "cannot mark another process's attempt")
            marker=self.folder/"attempted"/(batch_key+".json")
            require(not marker.exists() and not marker.is_symlink(),"batch key already attempted; reconcile")
            receipt_new(marker,{"status":"CHILD_SPAWN_INTENT_AFTER_ACTUAL_HEAVY_LOCK",
                               "utc":utc(),"ticket":matches[0]})
            return marker

    @contextlib.contextmanager
    def admission(self,batch_key,wait,stop=lambda:False):
        path,row=self.enqueue(batch_key)
        fd=None;reason="cancelled";init=time.monotonic()
        try:
            first=True
            while True:
                require(not stop(),"own waiting ticket cancelled; no process launched")
                require(first or time.monotonic()-init<wait,"own queue wait expired; no process launched")
                first=False
                with self.guard():
                    rows=self.prune()
                    require(any(p==path and r==row for p,r in rows),"own ticket lost")
                    if rows[0]==(path,row):
                        candidate=checked_open(self.lock,self.meta["lock_identity"])
                        try:fcntl.flock(candidate,fcntl.LOCK_EX|fcntl.LOCK_NB)
                        except BlockingIOError:os.close(candidate)
                        except BaseException:os.close(candidate);raise
                        else:
                            fd=candidate;break
                require(time.monotonic()-init<wait,"own queue wait expired; no process launched")
                time.sleep(min(0.2,max(0.01,wait-(time.monotonic()-init))))
            require(not stop(),"own waiting ticket cancelled; no process launched")
            reason="released"
            yield fd,time.monotonic()-init,row["sequence"]
        finally:
            try:
                with self.guard():
                    if path.exists():self.retire(path,row,reason)
            finally:
                if fd is not None:os.close(fd)

    def inspect(self):
        # Read-only inspection: no stale-ticket removal or work admission.
        with self.guard():
            return [{"sequence":r["sequence"],"batch_key":r["batch_key"],"live":self.is_live(r)} for _,r in self.tickets()]


def memory_available():
    mem={line.split(":")[0]:line.split(":")[1].strip() for line in Path("/proc/meminfo").read_text().splitlines() if ":" in line}
    available=int(mem["MemAvailable"].split()[0])*1024
    limits=[]
    # Linux cgroup v2: check current membership and every visible ancestor.
    cg=next((x.split(":",2)[2] for x in Path("/proc/self/cgroup").read_text().splitlines() if x.startswith("0::")),None)
    base=Path("/sys/fs/cgroup").resolve()
    if cg is not None:
        p=(base/cg.lstrip("/")).resolve()
        require(p.is_relative_to(base),"unsafe cgroup membership")
        if not p.is_dir():p=base # delegated mount may be rooted at this namespace
        while p.is_relative_to(base):
            m=p/"memory.max";c=p/"memory.current"
            if m.is_file() and c.is_file():
                limit=m.read_text().strip()
                if limit!="max":limits.append(max(0,int(limit)-int(c.read_text().strip())))
            if p==base:break
            p=p.parent
    return {"host_available_bytes":available,"finite_cgroup_headrooms_bytes":limits,
            "effective_available_bytes":min([available]+limits),"cgroup_v2_visible":cg is not None}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode",choices=["init","dry-run","run"])
    ap.add_argument("--lock",required=True,type=Path)
    ap.add_argument("--queue",required=True,type=Path)
    ap.add_argument("--confirm-drained",action="store_true")
    ap.add_argument("--batch-key")
    ap.add_argument("--frame-count",type=int)
    ap.add_argument("--receipt",type=Path)
    ap.add_argument("--wait",type=float,default=1800)
    ap.add_argument("--min-available-mib",type=int)
    # Explicit separator so arguments for native tool remain untouched.
    if "--" in sys.argv:
        i=sys.argv.index("--");argv=sys.argv[1:i];cmd=sys.argv[i+1:]
    else:argv=sys.argv[1:];cmd=[]
    a=ap.parse_args(argv)
    try:
        require(math.isfinite(a.wait) and a.wait>=0 and (a.min_available_mib is None or a.min_available_mib>0),"invalid resource policy")
        if a.mode=="init":
            require(not cmd,"init cannot run a command")
            init_queue(a.lock,a.queue,a.confirm_drained)
            print(json.dumps({"status":"INITIALIZED_AFTER_COORDINATOR_DRAIN_ASSERTION","render_started":False}));return 0
        q=Queue(a.lock,a.queue)
        if a.mode=="dry-run":
            require(not cmd,"dry-run launches no command")
            print(json.dumps({"status":"DRY_RUN_ONLY","queue":q.inspect(),"memory":memory_available(),"render_started":False}));return 0
        require(a.frame_count is not None and 1<=a.frame_count<=12,"future batch max12 frames (prefer 8–12)")
        require(a.min_available_mib is not None,"run requires measured explicit minimum available MiB")
        require(a.receipt is not None and a.receipt.parent.is_dir() and not a.receipt.exists() and not a.receipt.is_symlink(),
                "fresh private receipt path required")
        require(a.batch_key and cmd and Path(cmd[0]).name not in ("flock","fifo_admission.py"),
                "run requires batch-key and direct non-nested command")
        cancelled=False
        def request_cancel(_signum,_frame):
            nonlocal cancelled
            cancelled=True
        prev={n:signal.signal(n,request_cancel) for n in (signal.SIGINT,signal.SIGTERM)}
        try:
            with q.admission(a.batch_key,a.wait,lambda:cancelled) as (fd,qwait,ticket):
                mem=memory_available()
                acquired=utc()
                require(not cancelled,"own ticket cancelled before child start")
                require(mem["effective_available_bytes"]>=a.min_available_mib*1024**2,
                        "measured memory headroom below configured minimum; no child, choose safer batch")
                print(json.dumps({"status":"ADMITTED","ticket":ticket,"queue_wait_s":qwait,"memory":mem}),flush=True)
                start=time.monotonic()
                # If wrapper/renderer dies after this marker, its exact key stays
                # blocked even after kernel release. Producer must reconcile
                # actual verified receipts / missing frames before a new key.
                q.mark_attempt(a.batch_key,ticket)
                # Same original flock fd inherited by child, so parent exit does
                # not release exclusivity while direct renderer is still alive.
                p=subprocess.Popen(cmd,pass_fds=(fd,),start_new_session=True)
                code=p.wait() # cancellation after start does not signal or kill child
                record={"status":"CHILD_EXIT","ticket":ticket,"batch_key":a.batch_key,"frame_count":a.frame_count,
                        "admitted_utc":acquired,"ended_utc":utc(),"queue_wait_s":qwait,
                        "returncode":code,"process_s":time.monotonic()-start,
                        "memory_at_admit":mem,"memory_after_child":memory_available(),
                        "cancel_requested_during_child":cancelled}
                receipt_new(a.receipt,record)
                print(json.dumps(record),flush=True)
                return code if code>=0 else 128-code
        finally:
            for n,handler in prev.items():signal.signal(n,handler)
    except (Blocked,OSError,ValueError,KeyError,StopIteration) as e:
        print("BLOCKED:",str(e),file=sys.stderr);return 2


if __name__=="__main__":
    raise SystemExit(main())
