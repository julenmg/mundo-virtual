from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

from common.ids import derive_traceparent
from common.telemetry import create_tracer_provider


def test_spans_reach_the_given_exporter_with_the_service_name() -> None:
    exporter = InMemorySpanExporter()
    provider = create_tracer_provider("bank", exporter)

    with provider.get_tracer("test").start_as_current_span("transfer"):
        pass
    provider.force_flush()

    (span,) = exporter.get_finished_spans()
    assert span.name == "transfer"
    assert span.resource.attributes["service.name"] == "bank"


def test_a_derived_traceparent_continues_as_the_same_trace() -> None:
    exporter = InMemorySpanExporter()
    provider = create_tracer_provider("bank", exporter)
    traceparent = derive_traceparent(1, "action", 7)
    context = TraceContextTextMapPropagator().extract({"traceparent": traceparent})

    with provider.get_tracer("test").start_as_current_span("transfer", context=context):
        pass
    provider.force_flush()

    (span,) = exporter.get_finished_spans()
    assert span.context is not None
    assert f"{span.context.trace_id:032x}" == traceparent.split("-")[1]
