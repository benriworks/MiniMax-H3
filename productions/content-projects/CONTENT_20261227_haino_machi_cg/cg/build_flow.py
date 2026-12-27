"""Build only our local solver. Execute the compiler inside a scoped VC environment."""
from config import *
import subprocess, tempfile
def compile_solver():
    vs=[p for kind in ('ProgramFiles','ProgramFiles(x86)') for p in sorted((Path(os.environ[kind])/'Microsoft Visual Studio').glob('*/*/VC/Auxiliary/Build/vcvars64.bat')) if p.with_name('vcvarsall.bat').exists()]
    if not vs:raise FileNotFoundError('Visual Studio x64 C++ build tools required')
    lines=subprocess.check_output(['cmd.exe','/d','/s','/c','call vcvars64.bat >nul && set'],cwd=vs[-1].parent,text=True,errors='replace').splitlines()
    env={k.upper():v for k,v in os.environ.items()}
    for line in lines:
        k,_,v=line.partition('=')
        if k.upper() in ('INCLUDE','PATH','LIB','LIBPATH','VCTOOLSINSTALLDIR'):env[k.upper()]=v
    cc=Path(env['VCTOOLSINSTALLDIR'])/'bin/Hostx64/x64/cl.exe'
    code=SRC/'vortex.cpp'
    dst=Path(tempfile.gettempdir())/'vortex'/sha(code)[:12]
    dst.mkdir(exist_ok=True,parents=True)
    if not (dst/'vortex.dll').exists():
        subprocess.run([str(cc),'/nologo','/O2','/fp:fast','/EHsc','/openmp','/std:c++17','/MT','/LD',str(code),
                         '/link','/OUT:vortex.dll'],env=env,cwd=dst,check=True)
    return dst/'vortex.dll'
if __name__=='__main__':print(compile_solver())
