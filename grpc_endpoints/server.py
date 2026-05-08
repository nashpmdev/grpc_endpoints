"""Minimal gRPC server for demo.v1.DemoService (SayHello, Echo)."""

from concurrent import futures
import logging
import os

import grpc
from grpc_reflection.v1alpha import reflection

from demo.v1 import demo_pb2
from demo.v1 import demo_pb2_grpc


class DemoService(demo_pb2_grpc.DemoServiceServicer):
    def SayHello(self, request, context):
        name = (request.name or "").strip()
        if not name:
            name = "stranger"
        return demo_pb2.HelloResponse(message=f"Hello, {name}!")

    def Echo(self, request, context):
        text = request.text
        # Unicode code-point count (aligned with Go utf8.RuneCount for typical text).
        rune_count = len(text)
        return demo_pb2.EchoResponse(
            text=text,
            rune_count=rune_count,
            upper=text.upper(),
        )


def serve():
    bind = os.environ.get("GRPC_BIND", "0.0.0.0:50051")
    max_workers = int(os.environ.get("GRPC_MAX_WORKERS", "10"))

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=max_workers))
    demo_pb2_grpc.add_DemoServiceServicer_to_server(DemoService(), server)

    service_names = (
        demo_pb2.DESCRIPTOR.services_by_name["DemoService"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(service_names, server)

    server.add_insecure_port(bind)
    server.start()
    logging.info("DemoService listening on %s (reflection enabled)", bind)
    server.wait_for_termination()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    serve()
