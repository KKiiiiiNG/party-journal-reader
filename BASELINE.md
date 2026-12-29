# party-journal-reader 云端基线

源自 [ZenXialai/qiushi-book](https://github.com/ZenXialai/qiushi-book) main 的 a5912c94d7fb989f50363bab6b7adab3521ccee7，保留 MIT、署名和第三方声明。README 仍是上游说明。当前 checkout 的 upstream 仅供拉取。未配置 origin，未发布。MIT 不覆盖期刊内容。

## 复测

Linux Python 3.12.14，已有 .venv。新环境先运行 python3 -m venv .venv 和 .venv/bin/python -m pip install -r requirements-cloud.txt（本次按 requirements.txt 安装后的环境快照）。

~~~sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python make.py --help
.venv/bin/python web/app.py --no-open --port 18720
~~~

另开终端访问 http://127.0.0.1:18720/ 和 /api/health。实测首页 200，健康接口 ok=true，源码版本 0.3.0。CLI 帮助正常。31 项中 25 通过，5 项依赖 Windows 分发目录、1 项依赖 Typst，均跳过。缺 Typst、字体和 Qiushi-Downloader，未验证联网生成 PDF 或 Windows 安装。仅本机使用。

## 来源核验

[群众网](https://www.qunzh.com/) 标明中共江苏省委机关刊《群众》杂志主办。由首页实际链接进入[思想理论版目录](https://www.qunzh.com/qzxlk/qz/2026/202623/)和[决策资讯版目录](https://www.qunzh.com/qzxlk/jczx/2026/202624/)。三页匿名 HTTPS GET 均为 200，两目录标题含期号、总期号并有相对链接。路径仅为样本。robots.txt 返回 404，自动采集权限尚未确认。未下载正文。遇登录、验证码或拒绝即停，限流时暂停。

## 开发顺序

1. 保留 make.py 调度、extract.py 提取、build.py 排版与 web/app.py 本地服务。先用虚构样本固定期号（来源、版本、年份、期号、总期号、目录 URL）和文章（所属期、顺序、标题、作者、原文 URL、内容块）契约，验证《求是》原有输出。
2. 核实使用条款和跨期目录差异后，分别接入《求是》和《群众》适配器，两版按版本区分，跟随实际链接。先验证目录去重与异常处理，再按许可处理正文。正文、图片、缓存及导出物留在仓库外。
3. 补齐 PDF 工具链后验证离线样本，再接 EPUB、Markdown 和 Obsidian／遴选知识库元数据。主动更新最后启用，加入限速、增量检查和失败退避。
