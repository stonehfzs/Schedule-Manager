import os
import subprocess
import sys
import time

def run_command(command, description):
    print(f"\n[INFO] 正在执行: {description}...")
    try:
        # 使用 subprocess.PIPE 并实时打印输出，而不是静默等待
        process = subprocess.Popen(
            command, 
            shell=True, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.STDOUT, 
            text=True, 
            encoding='utf-8',
            errors='replace'
        )
        
        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                print(f"  > {line.strip()}")
                sys.stdout.flush()

        if process.returncode == 0:
            print(f"[SUCCESS] {description} 完成！")
            return True
        else:
            print(f"[ERROR] {description} 失败，退出码: {process.returncode}")
            return False
    except Exception as e:
        print(f"[EXCEPTION] 执行 {description} 时发生错误: {str(e)}")
        return False

def main():
    # 1. 环境检查
    print("=== Cyberpunk Schedule Manager 自动化工作流 ===")
    
    # 2. 运行单元测试/语法检查 (如果有)
    # 这里先运行一次程序检查是否有立即崩溃的问题
    print("\n[STEP 1] 运行语法与导入检查...")
    # 使用双引号包裹路径以处理空格，并修复 Python 命令字符串
    check_cmd = f'"{sys.executable}" -c "import sys; sys.path.append(\'src\'); import main; print(\'Import OK\')"'
    if not run_command(check_cmd, "Python 代码导入测试"):
        return

    # 3. PyInstaller 打包
    print("\n[STEP 2] 开始 PyInstaller 打包 (OneFile)...")
    pyi_cmd = 'pyinstaller --noconfirm --onefile --windowed --name "ScheduleManager" --clean "src/main.py"'
    if not run_command(pyi_cmd, "PyInstaller 静态编译"):
        return

    # 4. Inno Setup 打包安装程序
    print("\n[STEP 3] 开始生成 Inno Setup 安装包...")
    innosetup_path = r"D:\Program Files\Inno Setup 7\ISCC.exe"
    if os.path.exists(innosetup_path):
        iscc_cmd = f'"{innosetup_path}" "installer_script.iss"'
        if not run_command(iscc_cmd, "Inno Setup 编译器"):
            return
    else:
        print(f"[WARNING] 未在 {innosetup_path} 找到 Inno Setup，跳过最后一步。")

    print("\n" + "="*40)
    print("✨ 所有自动化任务执行完毕！")
    print("可执行文件: dist/ScheduleManager.exe")
    print("安装包文件: dist-installer/ScheduleManager-Setup.exe")
    print("="*40)

if __name__ == "__main__":
    main()
