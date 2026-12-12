"""Host tests: real MicroNMEA parser/provider and extracted candidate sensor functions. No hardware."""
from pathlib import Path
import json,subprocess
r=Path.cwd();(r/'host').mkdir(exist_ok=True);p=dict(source_dir=r/'wadamesh',core_dir=r/'meshcomod');c=Path(p['core_dir']);lab=p;nmea=Path(lab['source_dir'])/'.pio/libdeps/LilyGo_TDeck_companion_radio_touch/MicroNMEA/src';d=r/'host-wada';d.mkdir(exist_ok=True)
(d/'Arduino.h').write_text('''#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <string>
extern uint32_t test_ms;
inline unsigned long millis(){return test_ms;}
inline void delay(unsigned long n){test_ms+=n;}
inline void yield(){++test_ms;}
constexpr int HIGH=1,LOW=0,OUTPUT=1;
inline void pinMode(int,int){} inline void digitalWrite(int,int){} inline int digitalRead(int){return 1;}
class Stream {public: virtual int available()=0;virtual int read()=0; void print(const char*){} void print(char){} virtual size_t write(uint8_t){return 1;} virtual size_t write(const uint8_t*,size_t n){return n;} void flush(){} };
class HardwareSerial: public Stream {public:int available(){return 0;}int read(){return -1;}void end(){}void setPins(int,int){}void begin(uint32_t){} };
''')
(d/'Mesh.h').write_text('#pragma once\n#include <Arduino.h>\nnamespace mesh { struct RTCClock { void setCurrentTime(long){} }; }\n')
(d/'RTClib.h').write_text('#pragma once\nstruct DateTime { template<class...T>DateTime(T...){} long unixtime(){return 0;} };\n')
(d/'esp32').mkdir(exist_ok=True)
(d/'esp32/TouchPrefsStore.h').write_text('#pragma once\n#include <stdint.h>\ninline uint32_t touchPrefsGetGpsBaud(uint32_t b){return b;} inline bool touchPrefsGpsBaudChosen(){return true;} inline bool touchPrefsSetGpsBaud(uint32_t){return true;} inline bool touchPrefsSetGpsBaudFound(uint32_t){return true;}\n')
(d/'WadaNmeaLocationProvider.h').write_bytes((Path(p['source_dir'])/'src/helpers/WadaNmeaLocationProvider.h').read_bytes())
source=(c/'src/helpers/sensors/EnvironmentSensorManager.cpp').read_text()
def extract(sig):
 a=source.index(sig);i=source.index('{',a)+1;j=i;depth=1
 while depth:depth+=(source[j]=='{')-(source[j]=='}');j+=1
 return source[a:j]
functions='\n'.join(extract(x) for x in ['bool EnvironmentSensorManager::querySensors(', 'void EnvironmentSensorManager::loop('])
code=r'''
#include <cassert>
#include <vector>
#include <climits>
#include "WadaNmeaLocationProvider.h"
#include <helpers/sensors/LocationFreshness.h>
void LocationProvider::sendSentence(const char*) {} // unused base transport stub
uint32_t test_ms=100;
#define ENV_INCLUDE_GPS 1
#define TELEM_CHANNEL_SELF 1
#define TELEM_PERM_LOCATION 2
#define TELEM_PERM_ENVIRONMENT 4
#define MESH_DEBUG_PRINTLN(...)
struct Input: Stream {
 std::string bytes;size_t pos=0;
 int available(){return bytes.size()-pos;} int read(){return pos<bytes.size()?bytes[pos++]:-1;}
 void line(std::string body){unsigned char checksum=0;for(char c:body)checksum^=c;char hex[8];snprintf(hex,sizeof(hex),"*%02X\r\n",checksum);bytes+="$"+body+hex;}
};
struct CayenneLPP {int gps=0; double lat=0,lon=0;void addGPS(int,double a,double b,double){gps++;lat=a;lon=b;}};
struct EnvironmentSensorManager {
 LocationProvider* _location;LocationFreshness _position_freshness;bool gps_active=true;
 int next_available_channel=2,_active_sensor_count=0;uint32_t gps_update_interval_sec=1;
 double node_lat=0,node_lon=0,node_altitude=0;
 struct Active {void (*query)(int,int,CayenneLPP&);int sub_channel;};Active _active_sensors[1];
 explicit EnvironmentSensorManager(LocationProvider& p):_location(&p){}
 bool querySensors(uint8_t,CayenneLPP&);void loop();
};
'''+functions+r'''
int cases=0;void check(bool value,const char* label){if(!value){fprintf(stderr,"FAIL %s\n",label);exit(1);}++cases;puts(label);}
std::string good="GPGGA,123519.00,1220.7360,N,06525.9260,W,1,08,0.9,42.0,M,0.0,M,,";
int main(){
 Input input;WadaNmeaLocationProvider gps(input);EnvironmentSensorManager sensor(gps);
 check(gps.getFixAgeMs()==UINT32_MAX,"startup has no transmit-eligible fix");gps.begin();gps.reset();
 check(gps.getFixAgeMs()==UINT32_MAX,"begin/reset do not revive stored parser position");
 input.line(good);sensor.loop();check(gps.getFixAgeMs()==0,"real parser accepts synthetic GGA as fresh");
 CayenneLPP fresh;sensor.querySensors(2,fresh);
#if FIELDKIT_LOCATION_TX_RELEASED
 check(fresh.gps==1,"released test variant allows fresh permitted position");
 check(fresh.lat>12.3455&&fresh.lat<12.3457,"sensor samples parsed position");
#else
 check(fresh.gps==0,"unreleased candidate suppresses even fresh permitted position");
#endif
 CayenneLPP denied;sensor.querySensors(0,denied);check(denied.gps==0,"permission absent suppresses location");
 sensor.gps_active=false;CayenneLPP off;sensor.querySensors(2,off);check(off.gps==0,"GPS off suppresses location");sensor.gps_active=true;
 test_ms+=10000;input.line("GPTXT,01,01,02,synthetic unrelated message");gps.loop();check(gps.getFixAgeMs()==10000,"non-position sentence does not refresh position age");
 input.bytes+="$GPGGA,wrong*00\r\n";gps.loop();check(gps.getFixAgeMs()==10000,"bad checksum cannot refresh position age");
 test_ms+=20001;sensor.loop();CayenneLPP stale;sensor.querySensors(2,stale);check(stale.gps==0&&gps.getFixAgeMs()==UINT32_MAX,"UART silence expires provider and cached location");
 test_ms+=2;input.line(good);sensor.loop();check(gps.getFixAgeMs()==0,"new valid fix recovers freshness");
 input.line("GPGGA,123520.00,1220.7360,N,06525.9260,W,0,00,99.9,42.0,M,0.0,M,,");gps.loop();CayenneLPP invalid;sensor.querySensors(2,invalid);check(gps.getFixAgeMs()==UINT32_MAX&&invalid.gps==0,"explicit invalid fix suppresses reply immediately");
 input.line(good);gps.loop();check(gps.getFixAgeMs()==0,"valid fix can recover after invalid status");gps.stop();check(gps.getFixAgeMs()==UINT32_MAX,"stop invalidates transmit freshness even without power pin");gps.begin();check(gps.getFixAgeMs()==UINT32_MAX,"restart requires a newly parsed fix");input.line(good);gps.loop();gps.reset();check(gps.getFixAgeMs()==UINT32_MAX,"reset invalidates old fix");input.line(good);gps.loop();gps.syncTime();check(gps.getFixAgeMs()==UINT32_MAX,"parser clear invalidates freshness");

 input.line("GPRMC,123521.00,A,1220.7360,N,06525.9260,W,0.0,0.0,141126,,,A");gps.loop();check(gps.getFixAgeMs()==0,"valid RMC refreshes position age");
 test_ms+=30000;check(gps.getFixAgeMs()==30000,"provider permits exact freshness boundary");++test_ms;check(gps.getFixAgeMs()==UINT32_MAX,"provider expires one millisecond beyond boundary");
 test_ms=UINT32_MAX-20;input.line(good);gps.loop();test_ms=15;check(gps.getFixAgeMs()==36,"provider freshness survives normal clock rollover");
 gps.stop();gps.begin();input.line("GPRMC,123522.00,V,1220.7360,N,06525.9260,W,0.0,0.0,141126,,,A");gps.loop();check(gps.getFixAgeMs()==UINT32_MAX,"invalid RMC cannot authorize a location");
 LocationFreshness cache;check(!cache.fresh(10,0,30000),"unsampled stored coordinates cannot transmit");cache.record(100,29000);check(cache.fresh(1100,0,30000),"cached fix age includes age when sampled at exact limit");check(!cache.fresh(1101,0,30000),"fresh provider cannot make stale cached coordinates fresh");check(!cache.fresh(100,0,30000),"expired cache remains invalid after clock wrap-like value");cache.record(UINT32_MAX-100,0);check(cache.fresh(50,0,30000),"monotonic subtraction handles ordinary millis rollover");cache.invalidate();check(!cache.fresh(60,0,30000),"explicit cache invalidation fails closed");cache.record(10,UINT32_MAX);check(!cache.fresh(11,0,30000),"unsupported provider freshness cannot authorize position");
 printf("%d cases passed\n",cases);
}
'''
(d/'freshness.cpp').write_text(code);results=[]
for released in [0,1]:
 exe=d/('test-'+str(released));cmd=['g++','-std=c++17','-DFIELDKIT_PRIVATE_LOCATION_POLICY=1','-DFIELDKIT_LOCATION_TX_RELEASED='+str(released),'-I'+str(d),'-I'+str(c/'src'),'-I'+str(nmea),str(d/'freshness.cpp'),str(nmea/'MicroNMEA.cpp'),'-o',str(exe)];subprocess.run(cmd,check=True);out=subprocess.run([str(exe)],check=True,capture_output=True,text=True).stdout;print(out);results.append({'release_test_variant':released,'output':out})
(r/'wada-freshness-test-results.json').write_text(json.dumps({'results':results,'limits':'Host tests with real parser and provider, mocked clock/serial/telemetry; not physical GPS validation'},indent=2)+'\n')
