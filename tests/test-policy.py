from pathlib import Path
import ast,json,subprocess
r=Path.cwd();(r/'host').mkdir(exist_ok=True);plan=dict(source_dir=r/'wadamesh',core_dir=r/'meshcomod');s=(Path(plan['source_dir'])/'src/MyMesh.cpp').read_text();a=s.index('uint8_t MyMesh::onContactRequest(');j=s.index('{',a)+1;depth=1
while depth:depth+=(s[j]=='{')-(s[j]=='}');j+=1
handler=s[a:j];preamble='\n#include <cstdint>\n#include <cstring>\n#include <cstdio>\n#include <cstdlib>\n#define ESP32 1\n#define HAS_TOUCH_UI 1\n#define TELEM_MODE_DENY 0\n#define TELEM_MODE_ALLOW_FLAGS 1\n#define TELEM_MODE_ALLOW_ALL 2\n#define TELEM_PERM_BASE 1\n#define TELEM_PERM_LOCATION 2\n#define TELEM_PERM_ENVIRONMENT 4\n#define TELEM_CHANNEL_SELF 1\n#define REQ_TYPE_GET_TELEMETRY_DATA 3\nbool exact=true;\nbool touchPrefsGetTelemLocExact(){return exact;}\nstruct CayenneLPP {\n int gps=0;bool voltage=false;double lat=0,lon=0,alt=0;uint8_t buf[32]{};\n void reset(){gps=0;voltage=false;}\n void addVoltage(int,float){voltage=true;}\n void addGPS(int,double x,double y,double z){++gps;lat=x;lon=y;alt=z;}\n uint8_t getSize(){return gps?20:4;}\n uint8_t* getBuffer(){return buf;}\n};\nstruct EnvironmentSensorManager {\n int next_available_channel=0;bool gps_active=false;\n double node_lat=12.3456,node_lon=-65.4321,node_altitude=42;\n // Deliberately model source validity independently: production query ignores it.\n bool provider_has_fix=false;unsigned fix_age_ms=0;\n struct Active {void (*query)(int,int,CayenneLPP&);int sub_channel;};Active _active_sensors[1]{};\n int _active_sensor_count=0;\n bool querySensors(uint8_t,CayenneLPP&);\n};\nstruct ContactInfo {uint8_t flags=0;};\nstruct Prefs {uint8_t telemetry_mode_base=2,telemetry_mode_loc=1,telemetry_mode_env=0;};\nstruct Board {int getBattMilliVolts(){return 4000;}};\nstruct MyMesh {\n Prefs _prefs;CayenneLPP telemetry;EnvironmentSensorManager sensors;Board board;\n void advertPosition(double& lat,double& lon){lat+=0.1;lon+=0.1;}\n uint8_t onContactRequest(const ContactInfo&,uint32_t,const uint8_t*,uint8_t,uint8_t*);\n};\nint checks=0;\nvoid check(bool ok,const char* label){if(!ok){fprintf(stderr,"FAIL %s\\n",label);exit(1);}++checks;puts(label);}\nuint8_t request(MyMesh& m,ContactInfo c,uint8_t mask=0){uint8_t data[4]={3,mask,0,0},reply[255]{};return m.onContactRequest(c,123,data,4,reply);}\n'
# Permission test deliberately isolates handler policy from independently tested freshness.
mock='''bool EnvironmentSensorManager::querySensors(uint8_t p,CayenneLPP& t) {if(p&2)t.addGPS(1,12.3456,-65.4321,42);return true;}'''
main='''int main(){
 ContactInfo yes{4},no{0};
 {MyMesh m;check(request(m,yes)>0&&m.telemetry.gps==1,"chosen approved contact receives permitted sensor output");}
 {MyMesh m;check(request(m,no)>0&&m.telemetry.gps==0,"chosen unapproved contact gets base only");}
 {MyMesh m;m._prefs.telemetry_mode_loc=2;request(m,yes);check(m.telemetry.gps==0,"Anyone mode cannot bypass chosen-contact policy even for approved identity");}
 {MyMesh m;m._prefs.telemetry_mode_loc=2;request(m,no);check(m.telemetry.gps==0,"Anyone mode does not grant strangers location");}
 {MyMesh m;m._prefs.telemetry_mode_loc=0;request(m,yes);check(m.telemetry.gps==0,"Never overrides contact grant");}
 {MyMesh m;request(m,yes);request(m,no);check(m.telemetry.gps==0,"revoked grant suppresses next position");}
 {MyMesh m;request(m,yes,2);check(m.telemetry.gps==0,"request mask can remove location");}
 {MyMesh m;m._prefs.telemetry_mode_base=0;check(request(m,yes)==0,"base deny suppresses response");}
 {MyMesh m;request(m,ContactInfo{1});check(m.telemetry.gps==0,"favorite flag is not location permission");}
 puts("9 policy cases passed");}
'''
f=r/'host/policy.cpp';f.write_text('#define FIELDKIT_PRIVATE_LOCATION_POLICY 1\n'+preamble+'\n'+mock+'\n'+handler+'\n'+main);exe=r/'host/policy-test';subprocess.run(['g++','-std=c++17',str(f),'-o',str(exe)],check=True);out=subprocess.run([str(exe)],capture_output=True,text=True,check=True).stdout;print(out);(r/'policy-test-results.json').write_text(json.dumps({'cases':9,'output':out,'limits':'Actual handler with mocked sensor; not hardware encryption validation'},indent=2)+'\n')
