# 实验一 · 远程调用编程实践（报告初稿）

> 这是一份基于老师实验 PDF 和本地运行结果整理的报告初稿。PDF 没有提供按分值拆开的评分表，提交前请按老师最新通知补充截图、封面或格式要求。

## 一、实验目的

使用同一个“按学号查询成绩”业务，对比 HTTP、XML-RPC、Pyro5 和 gRPC 四种远程调用方式，观察参数编码、接口绑定、返回值和失败边界的差异。

## 二、实验环境

- Windows 本地环境
- Python 3.12 兼容环境
- uv 管理依赖与运行命令
- 服务端口：HTTP 8611、XML-RPC 8612、Pyro5 8613、gRPC 8614

## 三、共享业务语义

四种实现共用 `grades.csv` 和 `find_grade(student_id)`。学号按字符串处理，因此 `000000000086` 的前导零不会丢失。成绩 `0` 通过 `found=true, grade=0` 表示，不能把 `0` 当成查不到。

## 四、四种调用方式

### 4.1 HTTP

服务路径为 `/grade`，GET 从查询串读取 `student_id`，POST 从表单读取。成功返回 200，未知学号返回 404，空学号返回 400，错误的 POST 内容类型返回 415。

### 4.2 XML-RPC

服务端在 `/RPC2` 注册 `query_grade`，客户端通过远程函数名发起调用，返回字典结果。

### 4.3 Pyro5

服务端暴露对象 `dzh.grade.202321396122` 和 `lookup_grade_dzh6122` 方法。客户端通过 URI 获取代理，再调用远程对象。

### 4.4 gRPC

`grade.proto` 定义 `GradeService.ReadGrade`、`GradeRequest.student_id` 和 `GradeReply.found/grade`。客户端与服务端 stub 由 Protobuf 生成。

## 五、验证用例

- `202321396122` 返回 92
- `000000000086` 返回 86，保留前导零
- `000000000001` 返回 0，仍然是已找到
- `000000000000` 返回未找到
- HTTP 覆盖 GET、POST、空输入和非法 Content-Type

## 六、运行结果

执行命令：

```powershell
uv sync --python 3.12
uv run python tests/run_all.py
```

本次本地运行结果：

```text
[PASS] http
[PASS] xmlrpc
[PASS] pyro
[PASS] grpc
4/4 checks passed.
```

## 七、对比与理解

四种实现的业务函数保持不变，变化主要发生在调用层。HTTP 显式暴露方法、路径、状态码和 JSON 边界。XML-RPC 自动处理函数参数与返回值的编解码。Pyro5 增加了对象标识、对象代理和暴露方法。gRPC 使用协议文件和生成代码把接口约束写得更明确。

一次超时不能直接证明服务端没有执行。客户端可能只是在等待回复时失去连接，因此重试、幂等和请求去重仍然需要单独设计。

## 八、提交前待确认

- 老师是否要求提交 `grade_pb2.py` 与 `grade_pb2_grpc.py`
- 是否要求运行截图、实验报告封面或指定压缩包目录
- 是否有 PDF 之外的最新提交截止时间和评分细则
