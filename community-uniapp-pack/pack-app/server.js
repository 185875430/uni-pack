const express = require('express');
const app = express();
const { exec } = require('child_process');
const port = 8083;

app.use(express.json());

// 设置静态文件目录
app.use(express.static('views'));

app.post('/package', (req, res) => {
    const { env, versionNum, gitBranch, packageType } = req.body;
    console.log(`打包 ${env}环境, ${versionNum}版本(UNI_V), ${gitBranch}配置版本(CFG_V), ${packageType}包类型.`);

    exec(`cd .. && sh pack.sh ${env} ${versionNum} ${gitBranch} ${packageType}`, (error, stdout, stderr) => {
        if (error) {
            console.error(`Error: ${error}`);
            return res.status(500).json({ error: `Error: ${error}` });
        }
        if (stderr) {
            console.error(`Stderr: ${stderr}`);
        }
        console.log(`Stdout: ${stdout}`);
        res.json({ message: `打包成功 ${env}环境, ${versionNum}版本(UNI_V), ${gitBranch}配置版本(CFG_V), ${packageType}包类型` });
    });
});

app.post('/update-art', (req, res) => {
    const { env, gitNum, cfgVersion, packageType } = req.body;
    
    console.log(`更新美术资源, ${env}环境, ${gitNum}分支, ${cfgVersion}配置版本, ${packageType}包类型.`);
    
    exec(`cd .. && sh publish_cfg.sh ${env} ${packageType} ${gitNum} ${cfgVersion}`, (error, stdout, stderr) => {
        if (error) {
            console.error(`Error: ${error}`);
            return res.status(500).json({ error: `Error: ${error}` });
        }
        if (stderr) {
            console.error(`Stderr: ${stderr}`);
        }
        console.log(`Stdout: ${stdout}`);
        res.json({ message: `更新成功` });
    });
});



// 启动服务器
app.listen(port, () => {
    console.log(`http://localhost:${port}`);
});