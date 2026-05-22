env=$1        # 环境: test/prod
packageType=$2  # 包类型: chaotian/bonbon
gitBranch=$3  # Git分支
cfgVersion=$4 # 配置表版本

# 根据包类型确定设备类型
if [ "$packageType" = "chaotian" ]; then
    deviceType='gn'  # 超甜包
else
    deviceType='hw'  # bonbon包
fi

# 验证环境参数
if [ "$env" != "test" ] && [ "$env" != "prod" ]; then
    echo "错误: 环境参数不正确，请使用 test 或 prod"
    exit 1
fi

# 拉代码
upDate() {
    echo "to branch $gitBranch"
    cd ../$1
    # git reset --hard
    # git checkout $gitBranch
    # echo "$1====>:$gitBranch"
    # git pull
}

# 更新 community-cfg 和 community-uniapp
upDate community-cfg
upDate community-uniapp

# 执行预启动命令
yarn cfg

cfg_dir="../community-uniapp-release/cdn/resource/$env/$deviceType/cfg/$cfgVersion"
mkdir -p $cfg_dir


# 复制 community-uniapp config 配置文件
cfg_files=("cfg.json")
svg_files=("svg.json")
art_files=("Art.json" "ArtSize.json" "Emoji.json")
lang_files=("LangMap.json")
for file in "${cfg_files[@]}"; do
  if [ -f "../community-uniapp/common/data/$file" ]; then
    cp "../community-uniapp/common/data/$file" "$cfg_dir/"
  else
    echo "警告: uniapp 配置文件 $file 不存在"
  fi
done

for file in "${svg_files[@]}"; do
  if [ -f "../community-uniapp/common/svg/$file" ]; then
    cp "../community-uniapp/common/svg/$file" "$cfg_dir/"
  else
    echo "警告: uniapp 配置文件 $file 不存在"
  fi
done

for file in "${art_files[@]}"; do
  if [ -f "../community-uniapp/common/res/$file" ]; then
    cp "../community-uniapp/common/res/$file" "$cfg_dir"
  else
    echo "警告: uniapp 配置文件 $file 不存在"
  fi
done

for file in "${lang_files[@]}"; do
  if [ -f "../community-uniapp/common/lang/$file" ]; then
    cp "../community-uniapp/common/lang/$file" "$cfg_dir"
  else
    echo "警告: uniapp 配置文件 $file 不存在"
  fi
done

# 复制 community-uniapp art 配置文件
art_dir="../community-uniapp-release/cdn/resource/$env/$deviceType/art/"
mkdir -p $art_dir
cp -r "../community-uniapp/common/res/art/"* "$art_dir"


# 提交 release 目录
cd "../community-uniapp-release" || exit
git add .
git commit -m "release cfg v$cfgVersion"
git push