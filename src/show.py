# python3 src/show.py <khanda> <n>  : print verses compactly for translating
import sys,importlib.util
sys.argv_saved=sys.argv; spec=importlib.util.spec_from_file_location('b','src/build.py')
src=open('src/build.py').read().split('\nK=sys.argv[1]')[0]; g={}; exec(src,g)
k,n=sys.argv[1],int(sys.argv[2])
t,vs=g['parse_sa'](open(f'src/{k}-{n:02d}_sa.txt').read())
print('#',k,n,t,len(vs))
for v in vs: print(f"{v['n']}{' ['+v['speaker_sa']+']' if 'speaker_sa' in v else ''} "+v['sa'].replace('\n',' '))
