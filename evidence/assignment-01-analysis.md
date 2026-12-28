# 实验一：远程调用编程实践（资料融合分析）

来源文件：`202321396122_董照红_实验一远程调用编程实践.pdf`

本文件只整理老师给出的实验要求、验收标准和实现边界，供网站复习路线与后续作业文件制作使用。它不替代正式实验报告，也不直接提交作业。

## 1. 实验目标

实验要求用 Python 编写客户端和服务端，通过同一个“按学号查询成绩”的业务，依次体验四种远程调用方式，并观察参数传递、返回值和错误边界。

1. 标准库 HTTP，使用 `http.server` 与 `urllib`，分别完成 GET 和 POST。
2. XML-RPC，把本地 `find_grade` 注册为远程函数 `query_grade`。
3. Pyro5，创建带暴露方法的远程对象，体验类似 Java RMI 的对象调用。
4. gRPC 扩展，使用 Protobuf 定义类型明确的 `ReadGrade` 查询接口，并生成客户端/服务端代码。

四种方式共用一份成绩数据和同一组查询用例。这样比较的重点是调用层变化，而不是业务逻辑变化。

## 2. 建议的目录与文件

实验资料隐含的可运行目录为 `py-remote-call`。按文档内容，应至少包含以下文件。

```text
py-remote-call/
  pyproject.toml
  grades.csv
  grades.py
  grade_checks.py
  http_server.py
  http_client.py
  xmlrpc_server.py
  xmlrpc_client.py
  pyro_server.py
  pyro_client.py
  grade.proto
  grpc_server.py
  grpc_client.py
  tests/
    run_all.py
```

运行 gRPC 代码生成后，还会出现两个生成文件。

```text
grade_pb2.py
grade_pb2_grpc.py
```

生成文件属于构建产物。提交时是否一并提交，应遵守老师的仓库或压缩包要求。为了让他人能复现，建议保留 `grade.proto`，并在说明中写清生成命令。

## 3. 环境与依赖

文档记录的验证环境是 Windows 11、Python 3.12.9 和 uv 0.13.5。项目声明 Python `>=3.10`，依赖固定为：

```toml
[project]
name = "py-remote-call"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = [
    "Pyro5==5.17",
    "grpcio==1.76.0",
    "grpcio-tools==1.76.0",
    "protobuf==6.33.5",
]
```

在项目根目录执行：

```powershell
uv sync --python 3.12
```

随后所有命令都从项目根目录执行，并优先使用 `uv run`，避免调用到系统中另一套 Python。

## 4. 共享数据模型

`grades.csv` 是 UTF-8 CSV，包含 `student_id,grade` 两列。学号必须作为字符串读取，不能转成整数，否则前导零会丢失。文档中的三条自定义数据为：

```csv
student_id,grade
202321396122,92
000000000086,86
000000000001,0
```

`grades.py` 使用 `csv.DictReader` 读取文件，采用 `encoding="utf-8-sig"` 和 `newline=""`，然后建立字典。查询函数 `find_grade(student_id)` 返回两个形状之一。

```python
{"found": True, "grade": 92}
{"found": False}
```

成绩为 0 时必须返回 `found=True, grade=0`。不能写成“成绩为假就当作查不到”。

## 5. 四种实现的验收点

### 5.1 HTTP GET 和 POST

服务端监听 `127.0.0.1:8611`，路径为 `/grade`。GET 从 URL 查询串读取 `student_id`，POST 从 `application/x-www-form-urlencoded` 表单体读取相同字段。两条路径最终都调用 `find_grade` 并返回 JSON。

状态约定如下。

| 情况 | HTTP 状态 | JSON |
|---|---:|---|
| 已找到成绩 | 200 | `{"found": true, "grade": n}` |
| 学号不存在 | 404 | `{"found": false}` |
| 缺少或为空的 `student_id` | 400 | `{"error": "student_id is required"}` |
| POST 类型不是表单 | 415 | `{"error": "form data required"}` |
| 请求体长度非法 | 400 | `{"error": "invalid request body"}` |
| 路径不是 `/grade` | 404 | `{"error": "unknown path"}` |

客户端需要分别跑 GET 和 POST，并覆盖四个学号。空学号用例是老师明确要求的一部分。

启动与运行：

```powershell
uv run python http_server.py
uv run python http_client.py
```

### 5.2 XML-RPC

XML-RPC 服务端监听 `127.0.0.1:8612`，通过 `/RPC2` 暴露 `query_grade`。服务端注册的是已有的 `find_grade`，客户端使用 `ServerProxy` 调用：

```python
proxy.query_grade(student_id)
```

客户端至少要验证三个已知成绩和一个不存在的学号，并检查返回字典的结构。

```powershell
uv run python xmlrpc_server.py
uv run python xmlrpc_client.py
```

### 5.3 Pyro5 远程对象

Pyro5 服务端监听 `127.0.0.1:8613`，对象类名为 `DongGradeDesk6122`，暴露方法为 `lookup_grade_dzh6122`，对象标识为 `dzh.grade.202321396122`。客户端使用固定 URI：

```text
PYRO:dzh.grade.202321396122@127.0.0.1:8613
```

服务端需要使用 `@expose`，客户端建议把 `_pyroTimeout` 设为 3 秒。这里的学习重点是先获得远程对象代理，再调用对象方法。

```powershell
uv run python pyro_server.py
uv run python pyro_client.py
```

### 5.4 gRPC 与 Protobuf

`grade.proto` 定义 `gradelab` 包和 `GradeService` 服务。

```protobuf
service GradeService {
  rpc ReadGrade (GradeRequest) returns (GradeReply);
}

message GradeRequest {
  string student_id = 1;
}

message GradeReply {
  bool found = 1;
  int32 grade = 2;
}
```

先生成代码，再启动服务。

```powershell
uv run -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. grade.proto
uv run python grpc_server.py
uv run python grpc_client.py
```

服务端监听 `127.0.0.1:8614`，线程池大小为 4。客户端创建 `GradeRequest`，调用 `ReadGrade` 时设置 3 秒超时，再把回复转换为和其他实现相同的结果字典。

客户端必须先判断 `reply.found`，再读取 `reply.grade`。成绩为 0 是有效结果，不能只按数值判断是否找到。

## 6. 一键验证

文档最后给出 `tests/run_all.py`。它会按 `http`、`xmlrpc`、`pyro`、`grpc` 四种服务依次执行：

1. 启动对应服务进程。
2. 等待服务输出 ready 行，最长 8 秒。
3. 运行对应客户端，最长 15 秒。
4. 在 `finally` 中终止服务。
5. gRPC 组在执行服务前自动运行 Protobuf 代码生成。

完整验证：

```powershell
uv run python tests/run_all.py
```

单独验证某个服务：

```powershell
uv run python tests/run_all.py http
uv run python tests/run_all.py xmlrpc
uv run python tests/run_all.py pyro
uv run python tests/run_all.py grpc
```

预期输出是四个服务均通过，最后显示：

```text
4/4 checks passed.
```

HTTP 还应明确展示查询结果。已知三个学号返回 200，未知学号返回 404。XML-RPC、Pyro5 和 gRPC 均应展示 92、86、0 以及未找到结果。

## 7. 评分与完成判断

PDF 没有列出按分值拆开的评分表。能从任务和一键脚本确定的验收点如下。

- 四种远程调用方案都能独立启动和调用。
- 四种方案共享同一份成绩查询语义，避免把业务差异误当成通信差异。
- HTTP 同时覆盖 GET、POST、空输入、未知路径、未知学号和非法请求类型。
- 学号按字符串处理，保留前导零，成绩 0 仍被识别为已找到。
- XML-RPC 方法注册名、Pyro5 对象 ID/暴露方法和 gRPC 服务/字段名与文档一致。
- gRPC 代码由 `grade.proto` 生成，客户端和服务端使用同一协议定义。
- `tests/run_all.py` 能从干净环境启动全部服务并显示 `4/4 checks passed.`。
- 报告中能解释四种方案的调用路径、参数序列化方式、返回结果与主要差异，而不只是贴运行截图。

## 8. 常见坑与排查顺序

1. **端口被占用**。8611 到 8614 分别对应 HTTP、XML-RPC、Pyro5、gRPC。先终止旧进程，再启动对应服务。
2. **启动顺序错误**。客户端先运行会连接失败。单独运行时要先启动服务，运行一键脚本则交给脚本管理。
3. **没有用 `uv run`**。系统 Python 可能缺少 Pyro5 或 gRPC 依赖。
4. **gRPC 生成文件缺失或过期**。修改 `grade.proto` 后重新运行 `grpc_tools.protoc`。
5. **Windows 编码问题**。CSV 使用 UTF-8，`utf-8-sig` 可处理带 BOM 的文件。终端乱码不等于接口返回乱码。
6. **学号被转成整数**。`000000000086` 会失去前导零，导致查询错误。
7. **把 0 当作未找到**。检查 `found` 字段，而不是写 `if grade`。
8. **HTTP POST Content-Type 不匹配**。服务端按表单解析，客户端必须发送 `application/x-www-form-urlencoded`。
9. **HTTP 响应体长度错误**。Content-Length 应使用 UTF-8 编码后的字节长度。
10. **XML-RPC 端点错误**。客户端地址必须包含 `/RPC2`。
11. **Pyro5 没有暴露方法或 URI 不一致**。检查 `@expose`、对象 ID、端口和客户端 URI 四处是否一致。
12. **gRPC 没有处理超时**。客户端调用应带 `timeout=3`，服务端退出时要在 `finally` 中停止服务器。
13. **一键脚本读不到 ready 行**。服务端启动提示必须立即 `flush=True`，否则脚本可能在 8 秒后超时。
14. **直接运行生成的 gRPC 文件**。生成文件不是入口，入口仍是 `grpc_server.py` 和 `grpc_client.py`。

## 9. 可融入复习网站的学习路线

这份实验把第二章的通信抽象落到可运行代码，推荐从“同一业务的四种实现”比较，而不是按文件顺序背 API。

1. 先画请求路径，客户端参数经过哪一层编码，服务端如何恢复，返回值在哪里转换。
2. 用 HTTP 对照显式的 URL、方法、状态码和 JSON。
3. 用 XML-RPC 对照自动序列化与函数注册。
4. 用 Pyro5 对照对象代理、对象标识和暴露方法。
5. 用 gRPC 对照 `.proto` 契约、生成代码、强类型消息和超时。
6. 最后运行一键脚本，观察它如何管理进程、等待 ready、执行客户端并清理服务。
7. 用一个反例收尾。成绩 `0` 和未找到必须靠 `found` 区分，这比“换一个框架”更能说明接口契约的重要性。

