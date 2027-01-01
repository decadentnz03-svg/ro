"""Actual small subprocess contention tests, no Blender or production locks."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from fifo_admission import Blocked, Queue, init_queue, proc_identity, memory_available

HELPER=Path(__file__).with_name("fifo_admission.py").resolve()
KEY=lambda n: f"{n:064x}"


def until(pred,seconds=6):
    end=time.monotonic()+seconds
    while not pred():
        if time.monotonic()>end:raise AssertionError("test condition timed out")
        time.sleep(.025)


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.r=Path(tmp.name);self.lock=self.r/"heavy.lock";self.lock.touch(mode=0o600)
        self.folder=self.r/"queue";init_queue(self.lock,self.folder,True)
        self.q=Queue(self.lock,self.folder);self.log=self.r/"child-log.txt"
        self.children=[]
        self.addCleanup(self.cleanup_children)

    def cleanup_children(self):
        # Only test fixture children, and only if still alive after test.
        for p in self.children:
            if p.poll() is None:p.terminate()
            try:p.wait(timeout=4)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            if p.stdout:p.stdout.close()
            if p.stderr:p.stderr.close()

    def spawn(self,n,label,sleep=.15,min_mib=1,wait=5):
        code="from pathlib import Path;import sys,time;p=Path(sys.argv[1]);f=p.open('a');f.write(sys.argv[2]+' start\\n');f.flush();time.sleep(float(sys.argv[3]));f.write(sys.argv[2]+' end\\n');f.close()"
        p=subprocess.Popen([sys.executable,str(HELPER),"run","--lock",str(self.lock),"--queue",str(self.folder),
            "--batch-key",KEY(n),"--frame-count","8","--wait",str(wait),"--min-available-mib",str(min_mib),
            "--receipt",str(self.r/f"receipt-{label}.json"),"--",sys.executable,"-c",code,str(self.log),label,str(sleep)],
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        self.children.append(p);return p

    def wait_ticket(self,n):
        until(lambda:len(self.q.inspect())==n)

    def done(self,p,code=0):
        out,err=p.communicate(timeout=9);self.assertEqual(p.returncode,code,(out,err))

    def test_fifo_order_cancellation_and_duplicate_batch(self):
        ino=self.lock.stat().st_ino
        with self.lock.open("r+") as guard:
            fcntl.flock(guard,fcntl.LOCK_EX)
            a=self.spawn(1,"A");self.wait_ticket(1)
            b=self.spawn(2,"B");self.wait_ticket(2)
            dup=self.spawn(1,"duplicate");self.done(dup,2)
            c=self.spawn(3,"C");self.wait_ticket(3)
            # Live waiters cannot be removed because of age.
            with self.q.guard():
                p,r=self.q.tickets()[1]
                with self.assertRaisesRegex(Blocked,"live ticket"):
                    self.q.retire(p,r,"dead")
            b.send_signal(signal.SIGTERM);self.done(b,2);self.wait_ticket(2)
            self.assertFalse(self.log.exists())
        self.done(a);self.done(c)
        self.assertEqual(self.log.read_text().splitlines(),["A start","A end","C start","C end"])
        self.assertEqual(self.lock.stat().st_ino,ino);self.assertEqual(self.q.inspect(),[])
        self.assertFalse((self.r/"receipt-B.json").exists())
        ra=json.loads((self.r/"receipt-A.json").read_text())
        rc=json.loads((self.r/"receipt-C.json").read_text())
        self.assertLess(ra["ticket"],rc["ticket"]);self.assertGreater(rc["queue_wait_s"],0)

    def test_four_producers_fifo_without_overlap(self):
        with self.lock.open("r+") as guard:
            fcntl.flock(guard,fcntl.LOCK_EX)
            children=[]
            for i,label in enumerate("ABCD",1):
                children.append(self.spawn(i,label,.08));self.wait_ticket(i)
        for child in children:self.done(child)
        self.assertEqual(self.log.read_text().splitlines(),[f"{label} {state}" for label in "ABCD" for state in ("start","end")])
        self.assertEqual(self.q.inspect(),[])

    def test_own_timeout_never_removes_live_predecessor(self):
        with self.lock.open("r+") as guard:
            fcntl.flock(guard,fcntl.LOCK_EX)
            a=self.spawn(1,"A");self.wait_ticket(1)
            b=self.spawn(2,"B",wait=0);self.done(b,2)
            self.assertEqual([x["batch_key"] for x in self.q.inspect()],[KEY(1)])
        self.done(a)
        self.assertEqual(self.log.read_text().splitlines(),["A start","A end"])

    def test_duplicate_same_process_and_own_cancel(self):
        p,row=self.q.enqueue(KEY(10))
        try:
            with self.assertRaisesRegex(Blocked,"duplicate"):
                self.q.enqueue(KEY(11))
        finally:
            with self.q.guard():self.q.retire(p,row,"cancelled")
        self.assertEqual(self.q.inspect(),[])

    def test_actual_dead_process_ticket_pruned(self):
        code="from fifo_admission import Queue;import sys,os;q=Queue(sys.argv[1],sys.argv[2]);q.enqueue(sys.argv[3]);os._exit(0)"
        p=subprocess.Popen([sys.executable,"-c",code,str(self.lock),str(self.folder),KEY(20)],
                           cwd=HELPER.parent);self.children.append(p)
        p.wait(timeout=4);self.assertEqual(p.returncode,0)
        rows=self.q.inspect();self.assertEqual(len(rows),1);self.assertFalse(rows[0]["live"])
        # Read-only inspect did not remove it. Next enqueue may reap proven dead.
        p1,r1=self.q.enqueue(KEY(21))
        self.assertEqual(len(self.q.inspect()),1)
        self.assertTrue(list((self.folder/"history").glob("*.dead.json")))
        with self.q.guard():self.q.retire(p1,r1,"cancelled")

    def test_parent_exit_child_inherits_original_lock(self):
        child_code="from pathlib import Path;import sys,time;p=Path(sys.argv[1]);f=p.open('a');f.write('orphan start\\n');f.flush();time.sleep(.7);f.write('orphan end\\n');f.close()"
        wrapper=("from fifo_admission import Queue;import sys,os,subprocess,time;q=Queue(sys.argv[1],sys.argv[2]);"
                 "cm=q.admission(sys.argv[3],2);fd,_,seq=cm.__enter__();q.mark_attempt(sys.argv[3],seq);"
                 "p=subprocess.Popen([sys.executable,'-c',sys.argv[4],sys.argv[5]],pass_fds=(fd,),start_new_session=True);os._exit(0)")
        p=subprocess.Popen([sys.executable,"-c",wrapper,str(self.lock),str(self.folder),KEY(30),child_code,str(self.log)],
                           cwd=HELPER.parent);self.children.append(p);p.wait(timeout=4)
        until(lambda:self.log.exists() and "orphan start" in self.log.read_text())
        # Parent dead; child still holds the SAME inherited kernel lock.
        with self.lock.open("r+") as f:
            with self.assertRaises(BlockingIOError):fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        duplicate=self.spawn(30,"orphan_replay",.02);self.done(duplicate,2)
        c=self.spawn(31,"next",.02);self.done(c)
        self.assertEqual(self.log.read_text().splitlines(),["orphan start","orphan end","next start","next end"])
        self.assertEqual(self.q.inspect(),[])

    def test_attempted_key_after_normal_completion_cannot_replay(self):
        p=self.spawn(35,"first",.01);self.done(p)
        q=self.spawn(35,"repeat",.01);self.done(q,2)
        self.assertEqual(self.log.read_text().splitlines(),["first start","first end"])
        self.assertTrue((self.folder/"attempted"/(KEY(35)+".json")).is_file())

    def test_active_cancellation_does_not_kill_child(self):
        p=self.spawn(40,"active",.6)
        until(lambda:self.log.exists() and "active start" in self.log.read_text())
        p.send_signal(signal.SIGTERM)
        self.done(p);self.assertEqual(self.log.read_text().splitlines(),["active start","active end"])
        rec=json.loads((self.r/"receipt-active.json").read_text())
        self.assertTrue(rec["cancel_requested_during_child"])

    def test_memory_gate_no_child(self):
        p=self.spawn(50,"blocked",min_mib=1+memory_available()["host_available_bytes"]//(1024**2)+10**6)
        self.done(p,2);self.assertFalse(self.log.exists());self.assertEqual(self.q.inspect(),[])
        self.assertFalse((self.r/"receipt-blocked.json").exists())

    def test_busy_init_and_unapproved_init(self):
        with self.assertRaisesRegex(Blocked,"explicitly confirm"):
            init_queue(self.lock,self.r/"unapproved",False)
        with self.lock.open("r+") as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            with self.assertRaisesRegex(Blocked,"busy"):
                init_queue(self.lock,self.r/"busy",True)
        self.assertFalse((self.r/"busy").exists())

    def test_same_host_birth_identity_and_replaced_lock_rejected(self):
        self.assertEqual(proc_identity(os.getpid())["uid"],os.getuid())
        self.lock.rename(self.r/"retained-original.lock");self.lock.touch(mode=0o600)
        with self.assertRaisesRegex(Blocked,"inode changed"):
            Queue(self.lock,self.folder)

    def test_other_pid_namespace_preserves_queue(self):
        qmeta=self.folder/"queue.json";original=json.loads(qmeta.read_text())
        other=dict(original);other["pid_namespace"]="pid:[0]";qmeta.write_text(json.dumps(other))
        with self.assertRaisesRegex(Blocked,"another host/boot/owner"):
            Queue(self.lock,self.folder)
        self.assertEqual(json.loads(qmeta.read_text()),other)
        qmeta.write_text(json.dumps(original))

    def test_pid_reuse_birth_is_not_same_live_waiter(self):
        # Synthetic forged *old* birth only; current actual process is untouched.
        old=dict(self.q.me);old["start_ticks"]-=1
        self.assertFalse(self.q.is_live(old))
        self.assertTrue(self.q.is_live(self.q.me))

    def test_dry_run_no_queue_mutation(self):
        before=self.q.inspect();p=subprocess.run([sys.executable,str(HELPER),"dry-run","--lock",str(self.lock),
             "--queue",str(self.folder)],capture_output=True,text=True,check=True)
        self.assertFalse(json.loads(p.stdout)["render_started"]);self.assertEqual(before,self.q.inspect())


if __name__=="__main__":
    unittest.main()
