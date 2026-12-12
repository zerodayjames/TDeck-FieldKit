from pathlib import Path
import json,subprocess,hashlib
r=Path.cwd();(r/'host').mkdir(exist_ok=True);p=dict(source_dir=r/'wadamesh',core_dir=r/'meshcomod');src=Path(p['source_dir']);core=Path(p['core_dir']);host=r/'host';host.mkdir(exist_ok=True)
def extract(s,sig):
 a=s.index(sig);j=s.index('{',a)+1;depth=1
 while depth:depth+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[a:j]
func=extract((src/'src/helpers/esp32/TouchPrefsStore.cpp').read_text(),'static void cfgApplyFieldKitProfile()')
code='''#include <cassert>
#include <cstdio>
#define FIELDKIT_PRIVATE_LOCATION_POLICY 1
struct Cfg { int tiles_from_sd=0,kb_force_legacy=0,unrelated=37; } s_cfg;
struct Prefs {bool marker=false,allow_begin=true;int writes=0;bool getBool(const char*,bool){return marker;}void end(){}bool begin(const char*,bool){return allow_begin;}void putBool(const char*,bool b){marker=b;writes++;}}s_prefs;
const char* TOUCH_NS="touch";bool s_begun=true,flush_ok=true;int flushes=0;
bool cfgFlush(){flushes++;return flush_ok;}
'''+func+'''
int main(){
 cfgApplyFieldKitProfile();assert(s_cfg.tiles_from_sd==1&&s_cfg.kb_force_legacy==1&&s_cfg.unrelated==37&&s_prefs.marker&&s_prefs.writes==1);puts("initial migration sets only map and keyboard profile fields");
 s_cfg.tiles_from_sd=0;s_cfg.kb_force_legacy=0;int n=flushes;cfgApplyFieldKitProfile();assert(flushes==n&&s_cfg.tiles_from_sd==0&&s_cfg.kb_force_legacy==0);puts("later configuration load preserves owner's subsequent choices");
 s_prefs.marker=false;flush_ok=false;cfgApplyFieldKitProfile();assert(!s_prefs.marker);puts("failed config flush cannot mark migration complete");
 flush_ok=true;cfgApplyFieldKitProfile();assert(s_prefs.marker&&s_cfg.tiles_from_sd&&s_cfg.kb_force_legacy);puts("migration can retry after failed persistence");
 s_prefs.marker=false;s_prefs.allow_begin=false;cfgApplyFieldKitProfile();assert(!s_prefs.marker&&!s_begun);puts("failed marker write leaves migration retryable");
}
''';f=host/'profile.cpp';f.write_text(code);exe=host/'profile-test';subprocess.run(['g++','-std=c++17',str(f),'-o',str(exe)],check=True);out=subprocess.run([str(exe)],capture_output=True,text=True,check=True).stdout;print(out)
assert len(out.splitlines())==5
print('5 migration cases passed')
