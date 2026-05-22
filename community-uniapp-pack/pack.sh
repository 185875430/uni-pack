#!/bin/bash

# WGT 自动化打包脚本
# 使用方式: ./pack.sh [环境] [版本号] [Git分支] [包类型]
# 示例: ./pack.sh test 1.0.0 master chaotian

# 参数说明
env=$1              # 打包环境: dev/test/prod
versionNum=$2       # 版本号，例如: 1.0.0
gitBranch=$3        # 配置版本 CFG_V，例如: 3.3.0
packageType=$4      # 包类型，例如: chaotian, bonbon

# 默认值
if [ -z "$env" ]; then
    env="test"
fi

if [ -z "$versionNum" ]; then
    versionNum="1.0.0"
fi

if [ -z "$gitBranch" ]; then
    gitBranch="3.3.0"
fi

if [ -z "$packageType" ]; then
    packageType="chaotian"
fi

# 根据包类型确定文件名前缀
fileName=''
if [ "$packageType" = "chaotian" ]; then 
    fileName='gn'  # 超甜包
else
    fileName='hw'  # bonbon包
fi

echo "================================"
echo "Uniapp打包脚本"
echo "================================"
echo "环境: $env"
echo "版本号: $versionNum"
echo "配置版本(CFG_V): $gitBranch"
echo "包类型: $packageType ($fileName)"
echo "================================"

# 更新 Proj.ts 中的 UNI_V 与 CFG_V
updateProjVersion() {
    local versionName=$1
    local cfgVersion=$2
    local projPath="../community-uniapp/common/proj/Proj.ts"

    if [ ! -f "$projPath" ]; then
        return 1
    fi

    # 仅替换引号内版本号，避免整行替换时 // 注释导致 sed 分隔符冲突
    sed -i '' -E "s/(UNI_V: \")[^\"]*(\")/\1${versionName}\2/" "$projPath"
    sed -i '' -E "s/(CFG_V: \")[^\"]*(\")/\1${cfgVersion}\2/" "$projPath"
}


# 拉取最新代码
updateRepo() {
    repoName=$1
    needUpdate=$2
    
    echo ""
    echo "检查仓库: $repoName"
    
    cd ../
    cd $repoName
    
    if [ "$needUpdate" = "true" ]; then
        echo "更新代码: $repoName"
        git checkout .
        git reset --hard
        
        # 如果指定了分支，则切换到该分支
        if [ ! -z "$gitBranch" ]; then
            git checkout $gitBranch
            git fetch
            git reset --hard "origin/$gitBranch"
            echo "$repoName ====> 分支: $gitBranch"
        fi
        
        git pull
    else
        echo "跳过更新: $repoName"
    fi
}

# 更新代码（默认总是更新）
echo ""
echo "开始更新代码..."

# 如果指定了 gitBranch，则更新所有仓库并切换分支
# if [ -z "$gitBranch" ]; then
#     updateRepo community-cfg
#     updateRepo community-uniapp
# else
#     updateRepo community-cfg true
#     updateRepo community-uniapp true
# fi

# 进入 uniapp 项目目录
cd ../community-uniapp

# 更新 Proj.ts 版本号
echo ""
echo "================================"
echo "更新版本号..."
echo "================================"

echo "版本号(UNI_V): $versionNum"
echo "配置版本(CFG_V): $gitBranch"

# 更新 Proj.ts
updateProjVersion $versionNum $gitBranch

if [ $? -ne 0 ]; then
    echo ""
    echo "================================"
    echo "版本号更新失败！"
    echo "================================"
    exit 1
fi

echo ""
echo "================================"
echo "开始构建 uniapp 包..."
echo "================================"

# 根据环境执行对应的打包命令
case $env in
    dev)
        echo "执行 dev 环境打包..."
        BUILD_ENV=dev node script/build-wgt-env.js
        ;;
    test)
        echo "执行 test 环境打包..."
        BUILD_ENV=test node script/build-wgt-env.js
        ;;
    prod)
        echo "执行 prod 环境打包..."
        BUILD_ENV=prod node script/build-wgt-env.js
        ;;
    *)
        echo "错误: 不支持的环境 '$env'"
        echo "支持的环境: dev/test/prod"
        exit 1
        ;;
esac

# 检查打包是否成功
if [ $? -ne 0 ]; then
    echo ""
    echo "打包失败！"
    exit 1
fi

# echo "开始复制 WGT 文件..."


# 调用 Python 脚本复制文件
cd ../community-uniapp-pack
python3 pack.py $env $versionNum $fileName $packageType $gitBranch

if [ $? -ne 0 ]; then
    echo "文件复制失败！"
    exit 1
fi

# 提交 release 目录
# cd "../community-uniapp-release" || exit
# git pull
# git add .
# git commit -m "release uni $2"  
# git push

echo ""
echo "打包完成！"
echo ""

