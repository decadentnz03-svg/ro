"""Word-clock-directed Episode 01. Every utterance has a story motive, place and physical camera."""
import json,math,csv,sys,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CAM={
# (eye, target, lens, interior-relative-to-lift)
 'opening':((-54,-8,4.7),(-43,-18.4,4.9),25,False),
 'monsterbank':((-48,-1.0,3.6),(-41,-11.0,6.1),24,False),
 'pickup':((-52,-12,4.4),(-43,-18.4,5.2),26,False),
 'monsterwide':((-42,0,4.8),(-39,-14,7.0),26,False),
 'grocery':((-9.2,-12.1,2.55),(-5.0,-15.2,1.60),29,False),
 'bath':((77.7,-34.4,2.65),(79.6,-29.9,1.75),32,False),
 'hotel':((-47,-23.4,9.8),(-39,-31.0,5.0),32,False),
 'cinema':((-19.1,-11.5,2.75),(-15.1,-17.1,3.8),29,False),
 'empty':((-19.8,-13.0,2.65),(-15.4,-18.1,1.55),27,False),
 'empty_an':((-19.9,-10.7,2.80),(-15.4,-15.8,1.55),29,False),
 'emptydetail':((-17.8,-15.4,2.5),(-15.8,-18.4,.95),33,False),
 'home':((-34.2,-12.8,2.55),(-30,-15.7,1.57),30,False),
 'dad':((2.0,-14.0,2.55),(5.9,-17.5,1.55),29,False),
 'twoshot_home':((-30.1,-10.2,2.65),(-29.8,-15.5,1.60),26,False),
 'dadplot':((-19.9,-15.4,3.1),(-15.6,-18.5,1.45),31,False),
 'rainwide':((3,-4,9.5),(18,-22,3.6),27,False),
 'schoolgeo':((7,-4,11.2),(26,-27,3.9),27,False),
 'grandma':((15.2,-14.6,2.60),(19.9,-18.4,1.65),29,False),
 'bridge':((-6.4,-5.6,4.4),(5.1,2.5,1.15),28,False),
 'schoolentry':((8.1,-12.6,2.65),(13.0,-17.7,1.85),27,False),
 'gymwide':((9.0,-24.7,3.15),(13.2,-32.2,2.10),27,True),
 'clock':((10.7,-26.5,5.0),(11.2,-20.1,6.5),54,True),
 'courtflood':((12.5,-12.5,3.75),(13,-19.6,1.5),28,False),
 'guard':((9.4,-14.0,3.0),(14.3,-18.1,1.65),29,False),
 'rescue':((-1.8,-8.6,3.75),(6.8,10.3,1.6),48,False),
 'splashstep':((9.5,-16.1,2.75),(13,-18.9,.95),34,False),
 'cry':((8.0,-25.8,3.15),(10.3,-29.7,1.8),38,True),
 'balcony':((10.3,-25.6,5.9),(13.0,-20.4,4.85),30,True),
 'viewhill':((13.0,-19.1,5.55),(-19,31,10.4),30,True),
 'cinemahill':((-23.5,42.0,9.55),(-19,33.0,11.0),28,False),
 'hillwide':((-35,16,12.5),(-8,37,9.0),28,False),
 'riverclue':((-25,5,8.2),(-17,-20,3.0),28,False),
 'gymdad':((9.5,-25.4,3.05),(12.7,-28.7,2.05),31,True),
 'gymwindow':((10.0,-33.5,3.4),(13.0,-27.5,3.0),27,True),
 'gymdark':((8.4,-25.6,3.15),(13.1,-31.6,2.05),27,True),
 'giantwindow':((9.4,-34.3,3.5),(12.6,-25.0,3.8),25,True),
 'crowdhug':((8.1,-25.6,3.45),(11.9,-29.7,1.9),29,True),
 'liftwide':((-6.0,-3.6,21.0),(13,-30,6.5),31,False),
 'lifttrack':((-5,-5,22),(13,-8,9.5),26,False),
 'cup':((14.0,-31.7,2.7),(16.8,-34,1.98),53,True),
 'floodmorning':((-6,-1.0,10.0),(15,-22,3.0),29,False),
 'ridgeday':((3.8,37.7,9.55),(-2.5,34.0,8.75),28,False),
 'ridgecommunity':((-29,17,12.0),(1,36,9.0),27,False),
 'ridgehomes':((1,39.0,9.6),(-5.0,33.5,9.0),28,False),
 'endservice':((3.6,36.8,9.35),(-2.0,34.8,8.65),29,False)
}
# actors values: role, measured anchor, expression, simple acting cue. Extra characters are staged as local life.
def A(role,anchor,face='smile',action='idle'):return [role,anchor,face,action]
AN=A('AN','an_home');BA=A('BA','dad_home');G=A('GIANT','demo_giant','concern','giantwalk')
gymA=A('AN','gym_an','concern');gymD=A('BA','gym_dad','concern');teacher=A('CO','gym_teacher','concern');child=A('CHILD','gym_child','concern');guard=A('GUARD','gym_guard','concern')
crowd=[A('C%d'%i,'gym_crowd%d'%i,'concern','sit') for i in range(12)]
ridgeA=A('AN','ridge','smile');ridgeD=A('BA','ridge_dad','smile');ridgeC=A('C0','ridge_customer','smile')
rows={}
def R(n,cam,mood,actors,action,target=None):
 rows[f'L{n:03}']={'camera_key':cam,'mood':mood,'cast':actors,'action':action,'qa_target':target if target is not None else (actors[0][0] if actors and actors[0][0]!='GIANT' else None)}
R(1,'opening','night',[G],'Hook: nhà tối và silhouette bên bờ sông')
R(2,'monsterbank','night',[G],'Người Gác Đêm đi dọc bờ')
R(3,'pickup','night',[A('GIANT','demo_giant','concern','lift')],'Nhấc nguyên căn nhà thực')
R(4,'monsterwide','night',[G],'Giữ silhouette và hướng đi lên đồi')
R(5,'grocery','day',[A('AN','grocery','smile','gesture'),A('C0','grocery_friend')],'Tiệm tạp hóa thật, hộp pin')
R(6,'bath','night',[A('MA','bath_mother','smile','gesture')],'Mẹ bật đèn trong phòng tắm')
R(7,'hotel','night',[],'Rooftop 48 bóng đèn thật; shot môi trường')
R(8,'cinema','night',[],'Rạp Bình Minh tối, nhận diện biển 2D')
R(9,'empty','day',[],'Match cut cùng lô đất, không còn rạp')
R(10,'emptydetail','day',[],'Nền sạch, cây mang đi; vắng có lý do')
R(11,'home','day',[A('AN','an_home','smile','gesture'),A('BA','dad_home','smile','repair')],'Giới thiệu An giữa phố có nhà thật')
R(12,'dad','day',[A('BA','electric_dad','smile','repair'),A('AN','electric')],'Ba sửa đèn trước tiệm')
R(13,'twoshot_home','day',[A('AN','an_home','concern'),A('C0','dad_home','smile','gesture')],'Bạn trêu An')
R(14,'empty_an','day',[A('AN','cinema','concern')],'Quay lại địa điểm đã thấy')
R(15,'dadplot','day',[A('BA','empty_dad','concern','lookdown'),A('AN','empty_plot','concern')],'Ba xem nền sạch')
R(16,'emptydetail','day',[],'Insert nền gạch sạch, không rubble')
R(17,'dadplot','day',[A('BA','empty_dad','concern','gesture'),A('AN','empty_plot','concern')],'Hai cha con, câu chìa khóa')
R(18,'rainwide','day',[],'Địa lý trước mưa, bắt đầu đổi trời')
R(19,'schoolgeo','day',[],'Sông uốn cạnh trường, đường thấp và cầu')
R(20,'grandma','day',[A('NGOAI','grandma','concern','gesture'),A('AN','child_school','smile')],'Bà chỉ mốc nước trên trường')
R(21,'grandma','day',[A('AN','child_school','smile'),A('NGOAI','grandma','concern')],'An tưởng nói quá')
R(22,'bridge','storm',[],'Cầu cũ chìm dần, mưa và nước rising')
R(23,'schoolentry','storm',[A('AN','school_entrance','concern','walk'),A('BA','guard','concern','walk'),A('C0','grandma','concern','walk')],'Người chạy vào nhà thể chất')
R(24,'gymwide','interior',[gymA,gymD,teacher]+crowd,'Sân thể chất thật, hàng người ngồi và đèn cửa sổ')
R(25,'clock','interior',[],'Insert 09:40 đúng lời')
R(26,'courtflood','storm',[],'Nước ngập sân ngoài')
R(27,'guard','storm',[A('GUARD','guard','concern','gesture')],'Bác bảo vệ thử lối ngoài')
R(28,'rescue','storm',[],'Xe cứu hộ phía bên kia cầu')
R(29,'clock','interior',[],'Insert 09:55')
R(30,'splashstep','storm',[],'Nước lên bậc cửa thể chất')
R(31,'cry','interior',[child,gymA,teacher]+crowd[0:5],'Trẻ khóc, người lớn lo')
R(32,'balcony','interior',[A('AN','gym_view','concern','gesture')],'An lên cửa sổ tầng cao')
R(33,'viewhill','storm',[],'Một tia chớp, không strobe')
R(34,'cinemahill','night',[],'Biển rạp thật trên đồi')
R(35,'cinemahill','night',[],'Giữ nhận diện rạp nguyên vẹn')
R(36,'hillwide','night',[],'Vén bí mật: nhà và tiệm bánh trên cao')
R(37,'riverclue','storm',[],'Nhìn lại vị trí thấp của xóm ven sông')
R(38,'cinemahill','night',[],'So khớp nhà nguyên vẹn')
R(39,'hillwide','night',[],'Địa lý của cú twist')
R(40,'gymdad','interior',[A('AN','gym_an','surprise','gesture'),gymD]+crowd[0:6],'An bảo tắt đèn')
R(41,'gymdad','interior',[gymD,gymA]+crowd[0:6],'Ba chưa tin')
R(42,'balcony','interior',[A('AN','gym_view','surprise','gesture'),A('BA','gym_view_dad','concern')],'Chỉ biển rạp qua cửa')
R(43,'splashstep','storm',[],'Nước tràn qua chân cửa')
R(44,'gymdad','interior',[gymD,gymA]+crowd[0:6],'Ba suy nghĩ')
R(45,'gymdad','interior',[A('BA','gym_dad','concern','nod'),gymA]+crowd[0:5],'Ba gật đầu')
R(46,'gymwindow','interior',[gymD,gymA]+crowd[0:6],'Đèn từng cửa tắt')
R(47,'clock','interior',[],'Insert 10:00')
R(48,'giantwindow','interior',[gymA,gymD,A('GIANT','giant_bridge','concern','giantcrouch')]+crowd[0:4],'Bàn tay khổng lồ ngoài cửa')
R(49,'crowdhug','interior',[gymA,gymD,child,teacher,A('GIANT','giant_bridge','concern','giantcrouch')]+crowd,'Mọi người ôm nhau')
R(50,'gymwide','interior',[gymA,gymD,teacher]+crowd,'Gym rung nhẹ')
R(51,'liftwide','storm',[A('GIANT','giant_bridge','concern','lift')],'Nhà thể chất được nâng thực trên địa hình')
R(52,'lifttrack','storm',[A('GIANT','giant_bridge','concern','lift')],'Người Gác Đêm đi lên đồi')
R(53,'cup','interior',[teacher],'Cốc trên bàn đứng nguyên, gym đặt nhẹ xuống',False)
R(54,'floodmorning','day',[],'Sáng, sông phủ con đường cũ')
R(55,'ridgeday','day',[ridgeA,ridgeD,A('C0','ridge_friend')],'Gia đình an toàn')
R(56,'ridgecommunity','day',[ridgeA,ridgeD],'Khu phố trên đồi có thật')
R(57,'ridgehomes','day',[ridgeA,ridgeD,ridgeC],'Đèn trở thành dấu hiệu tự chọn')
R(58,'endservice','day',[ridgeD,ridgeA],'Ba mở dịch vụ chuyển nhà')
R(59,'endservice','day',[ridgeD,ridgeA,ridgeC],'Callback công tắc và nụ cười')
def resolve():
 audio=ROOT/'05_output/ep01-audio-aligned'
 seg=json.loads((audio/'segments.json').read_text());words=json.loads((audio/'words.json').read_text())
 spec=importlib.util.spec_from_file_location('resolve',ROOT/'02_script/resolve_plan.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 shots=[]
 for idx,row in enumerate(seg['segments']):
  key=row['id'];w=words[row['word_index']];count=sum(x['word'].casefold()==w['word'].casefold() for x in words[:row['word_index']+1])
  sub=rows[key]
  shots.append({'shot':key,'cut_on_word':w['word'],'occurrence':count,'offset_s':-w['start'] if idx==0 else 0,'text':row['text'],'spoken':row['spoken'],'word_index':row['word_index'],**sub})
 plan=m.resolve(words,shots,24);plan['frames']=max(plan['frames'],math.ceil(seg['duration']*24));plan['shots'][-1]['frame_out']=plan['frames'];plan['shots'][-1]['last_pose_frame']=plan['frames']-1
 out=ROOT/'05_output/ep01-audio-aligned';(out/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));m.make_captions(plan,out/'captions.srt')
 print('PLAN',len(plan['shots']),'shots',len(words),'words',plan['frames'],'frames',flush=True)
if __name__=='__main__':resolve()
