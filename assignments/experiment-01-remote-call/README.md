# 实验一 · 远程调用编程实践

这份实现将同一个成绩查询业务分别放到 HTTP、XML-RPC、Pyro5 和 gRPC 中运行。它按老师提供的实验 PDF 整理，便于先本地验证，再由本人按课程要求提交。

## 运行

需要 Python 3.10+ 和 uv。项目根目录执行：

```powershell
uv sync --python 3.12
uv run python tests/run_all.py
```

脚本会先生成 gRPC 的 `grade_pb2.py` 与 `grade_pb2_grpc.py`，然后依次启动 8611、8612、8613、8614 端口上的服务，运行客户端并清理进程。预期最后显示 `4/4 checks passed.`

也可以单独运行一个服务，例如：

```powershell
uv run python tests/run_all.py http
```

## 关键约定

- 学号始终按字符串处理，保留前导零。
- 成绩 `0` 用 `found=true, grade=0` 表示，不能把 `0` 当成查不到。
- gRPC 客户端先检查 `reply.found`，再读取 `reply.grade`。
- 本地实验使用明文 localhost 端口，结果用于课程实验验证，不代表生产环境安全或可靠性。

## 提交前检查

请先阅读网站中的「实验与作业」页面和老师最新通知，确认是否需要提交生成的 gRPC 文件、运行截图、实验报告格式或压缩包结构。PDF 没有给出按分值拆开的评分表。
