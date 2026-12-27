
import os
import subprocess
import tempfile
from pathlib import Path


# ============================================================
# 1. 프로젝트 경로
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Level Zero SDK
LEVEL_ZERO_SDK = PROJECT_ROOT / "_sdk" / "level-zero"


# ============================================================
# 2. MSVC 환경 초기화
# ============================================================

VSDEVCMD = (
    Path(os.environ["ProgramFiles(x86)"])
    / "Microsoft Visual Studio"
    / "18"
    / "BuildTools"
    / "Common7"
    / "Tools"
    / "VsDevCmd.bat"
)

if not VSDEVCMD.exists():
    raise FileNotFoundError(f"VsDevCmd.bat not found: {VSDEVCMD}")

# 임시 배치 파일을 통해 VsDevCmd 실행 후 환경 변수 추출
with tempfile.NamedTemporaryFile(
    mode="w",
    suffix=".bat",
    delete=False,
    encoding="utf-8"
) as f:
    temp_bat = Path(f.name)

    f.write(
        f'@call "{VSDEVCMD}" -arch=x64 -host_arch=x64\n'
        '@if errorlevel 1 exit /b %errorlevel%\n'
        '@set\n'
    )

try:
    result = subprocess.run(
        ["cmd.exe", "/c", str(temp_bat)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True
    )
finally:
    temp_bat.unlink(missing_ok=True)

# 현재 Python Kernel에 환경 변수 적용
for line in result.stdout.splitlines():
    if "=" in line:
        key, value = line.split("=", 1)

        if key:
            os.environ[key] = value


# ============================================================
# 3. Level Zero SDK 초기화
# ============================================================

if not LEVEL_ZERO_SDK.exists():
    raise FileNotFoundError(
        f"Level Zero SDK not found: {LEVEL_ZERO_SDK}"
    )

include_dir = LEVEL_ZERO_SDK / "include"

header = include_dir / "level_zero" / "ze_api.h"

if not header.exists():
    raise FileNotFoundError(
        f"Level Zero header not found: {header}"
    )

# SDK 환경 변수
os.environ["LEVEL_ZERO_V1_SDK_PATH"] = str(LEVEL_ZERO_SDK)

# MSVC 헤더 탐색 경로
os.environ["INCLUDE"] = (
    str(include_dir)
    + ";"
    + os.environ.get("INCLUDE", "")
)

# Level Zero 라이브러리 탐색 경로
# SDK의 실제 lib 디렉터리 구조에 맞춰 조정 필요
lib_dir = LEVEL_ZERO_SDK / "lib"

if lib_dir.exists():
    os.environ["LIB"] = (
        str(lib_dir)
        + ";"
        + os.environ.get("LIB", "")
    )


# ============================================================
# 4. 초기화 결과 확인
# ============================================================

print("MSVC environment initialized.")
print("Compiler:", os.environ.get("CC", "MSVC via environment"))
print("INCLUDE:", bool(os.environ.get("INCLUDE")))
print("LIB:", bool(os.environ.get("LIB")))

print()
print("Level Zero SDK initialized.")
print("Header:", header.exists())
print("Library directory:", lib_dir.exists())
