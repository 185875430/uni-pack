# coding=utf-8
"""
WGT 文件复制脚本
将打包好的 wgt 文件从 community-uniapp 项目复制到当前目录和 release 目录
复制成功后自动删除源工程的原文件

使用方法:
python pack.py [env] [version] [file_name] [package_type] [git_branch]

参数说明:
- env: 环境 (dev/test/prod)，默认: test
- version: 版本号，默认: 1.0.0
- file_name: 文件名前缀 (gn/hw)，默认: gn
- package_type: 包语言 (zh/en/all)，默认: zh
- git_branch: Git分支，默认: dev

示例:
python pack.py test 1.0.0 gn zh dev
python pack.py prod 2.0.0 hw en master
"""

import os
import sys
import shutil
import json
from datetime import datetime

# 参数
env = sys.argv[1] if len(sys.argv) > 1 else "test"  # 环境: dev/test/prod
version_num = sys.argv[2] if len(sys.argv) > 2 else "1.0.0"  # 版本号
file_name = sys.argv[3] if len(sys.argv) > 3 else "gn"  # 文件名前缀: gn(国内) 或 hw(海外)
package_type = sys.argv[4] if len(sys.argv) > 4 else "zh"  # 包语言: zh, en, all 等
git_branch = sys.argv[5] if len(sys.argv) > 5 else "dev"  # Git 分支

print(f"\n环境: {env}")
print(f"版本号: {version_num}")
print(f"文件名前缀: {file_name}")
print(f"包语言: {package_type}")
print(f"Git分支: {git_branch}")


def ensure_dir(directory):
    """确保目录存在"""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"创建目录: {directory}")


def copy_wgt_files():
    """复制 WGT 文件到当前项目目录"""
    
    # 首先尝试从 community-uniapp 项目的 wgt 输出目录复制
    source_dir = f"../community-uniapp/dist/wgt/{env}"
    
    # 如果源目录不存在或为空，尝试从现有的旧目录结构复制
    if not os.path.exists(source_dir) or not os.listdir(source_dir):
        # 尝试从现有目录复制（任何版本）
        old_source_dir = f"./wgt"
        if os.path.exists(old_source_dir):
            # 查找现有版本目录
            existing_versions = [d for d in os.listdir(old_source_dir) 
                               if os.path.isdir(os.path.join(old_source_dir, d))]
            if existing_versions:
                # 查找包含 WGT 文件的版本目录
                wgt_version = None
                for version in sorted(existing_versions, reverse=True):
                    version_dir = os.path.join(old_source_dir, version)
                    files = os.listdir(version_dir)
                    if any(f.endswith('.wgt') for f in files):
                        wgt_version = version
                        break
                
                if wgt_version:
                    source_dir = os.path.join(old_source_dir, wgt_version)
                    print(f"\n⚠️  新源目录不存在，使用现有目录: {source_dir}")
                else:
                    print(f"\n❌ 错误: 未找到包含 WGT 文件的版本目录")
                    sys.exit(1)
            else:
                print(f"\n❌ 错误: 源目录不存在 - {source_dir}")
                print("请先执行 WGT 打包命令")
                sys.exit(1)
        else:
            print(f"\n❌ 错误: 源目录不存在 - {source_dir}")
            print("请先执行 WGT 打包命令")
            sys.exit(1)
    
    # 目标目录结构: wgt/ (本地目录不根据env创建子目录)
    target_dir = "./wgt"
    
    # print(f"\n源目录: {source_dir}")
    # print(f"目标目录: {target_dir}")
    
    # 确保目标目录存在
    ensure_dir(target_dir)
    
    # 复制所有文件
    copied_files = []
    wgt_file_name = None
    
    for filename in os.listdir(source_dir):
        source_file = os.path.join(source_dir, filename)
        target_file = os.path.join(target_dir, filename)
        
        if os.path.isfile(source_file):
            shutil.copy2(source_file, target_file)
            file_size = os.path.getsize(target_file)
            size_mb = file_size / (1024 * 1024)
            
            # 记录 WGT 文件名
            if filename.endswith('.wgt'):
                wgt_file_name = filename
            
            copied_files.append({
                "filename": filename,
                "size": f"{size_mb:.2f} MB",
                "path": target_file
            })
    
    # 生成打包信息文件
    # generate_build_info(target_dir, copied_files)
    
    return copied_files, wgt_file_name, source_dir


def copy_to_release(wgt_file_name):
    """复制 WGT 文件到 community-uniapp-release 目录"""

    if not wgt_file_name:
        print("\n⚠️  未找到 WGT 文件，跳过复制到 release 目录")
        return

    # 根据 packageType 确定目录名
    package_dir = file_name  # gn 或 hw
    
    # release 目录路径: packageType/gitBranch (移除env目录)
    release_base_dir = f"../community-uniapp-release/cdn/entry/{package_dir}/{git_branch}"

    print(f"\n开始复制到 Release 目录...")
    print(f"Release 目录: {release_base_dir}")

    # 源文件路径 - 本地目录结构
    source_wgt = f"./wgt/{wgt_file_name}"

    # 检查源文件
    if not os.path.exists(source_wgt):
        print(f"❌ 错误: WGT 文件不存在 - {source_wgt}")
        return

    # 确保 release 目录存在
    try:
        ensure_dir(release_base_dir)
    except Exception as e:
        print(f"⚠️  警告: 无法创建 release 目录 - {e}")
        print(f"可能是 community-uniapp-release 仓库不存在")
        return

    # 复制 WGT 文件
    target_wgt = os.path.join(release_base_dir, wgt_file_name)
    try:
        shutil.copy2(source_wgt, target_wgt)
        file_size = os.path.getsize(target_wgt)
        size_mb = file_size / (1024 * 1024)
        print(f"✅ 已复制到 Release: {wgt_file_name} ({size_mb:.2f} MB)")
    except Exception as e:
        print(f"❌ 复制 WGT 文件失败: {e}")
        return


    # print(f"\n📦 Release 路径: {release_base_dir}")
    # print(f"📦 WGT 文件: {wgt_file_name}")


def delete_source_files(source_dir, copied_files):
    """删除源工程的原文件或整个dist目录"""
    
    if not source_dir or not os.path.exists(source_dir):
        print(f"\n源目录不存在，跳过删除操作: {source_dir}")
        return
    
    # 检查是否是dist目录，如果是则删除整个目录
    if "dist" in source_dir:
        try:
            # 使用shutil.rmtree删除整个目录树
            shutil.rmtree(source_dir)
            return
        except Exception as e:
            print(f"删除dist目录失败: {e}")
            return
    
    # 如果不是dist目录，则按原逻辑删除单个文件
    deleted_count = 0
    failed_files = []
    
    for file_info in copied_files:
        filename = file_info["filename"]
        source_file = os.path.join(source_dir, filename)
        
        if os.path.exists(source_file):
            try:
                os.remove(source_file)
                deleted_count += 1
            except Exception as e:
                failed_files.append(filename)
        else:
            print(f"源文件不存在: {filename}")
    
    if failed_files:
        print(f"删除失败: {len(failed_files)} 个文件")
        for failed_file in failed_files:
            print(f"   - {failed_file}")
    
    # 如果源目录为空，尝试删除目录
    try:
        if os.path.exists(source_dir) and not os.listdir(source_dir):
            os.rmdir(source_dir)
    except Exception as e:
        print(f"无法删除空目录: {e}")


def generate_build_info(target_dir, files):
    """生成打包信息文件"""
    
    build_info = {
        "env": env,
        "version": version_num,
        "buildTime": datetime.now().isoformat(),
        "files": files
    }
    
    info_file = os.path.join(target_dir, "build-info.json")
    
    with open(info_file, "w", encoding="utf-8") as f:
        json.dump(build_info, f, ensure_ascii=False, indent=2)
    


def main():
    """主函数"""
    
    print("\n" + "=" * 50)
    print("开始复制 WGT 文件...")
    print("=" * 50)
    
    try:
        
        # 复制文件到本地
        files, wgt_file_name, source_dir = copy_wgt_files()
        
        # 复制到 release 目录
        copy_to_release(wgt_file_name)
        
        # 删除源工程的原文件
        delete_source_files(source_dir, files)
        
        
    except Exception as e:
        print(f"\n 复制失败: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

