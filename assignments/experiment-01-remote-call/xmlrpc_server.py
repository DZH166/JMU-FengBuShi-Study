from xmlrpc.server import SimpleXMLRPCServer

from grades import find_grade


if __name__ == "__main__":
    with SimpleXMLRPCServer(("127.0.0.1", 8612), logRequests=False) as server:
        server.register_function(find_grade, "query_grade")
        print("XML-RPC server ready at http://127.0.0.1:8612/RPC2", flush=True)
        server.serve_forever()
