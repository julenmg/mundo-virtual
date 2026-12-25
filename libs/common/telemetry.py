"""Tracing set-up shared by every part of the world."""

from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SpanExporter


def create_tracer_provider(service: str, exporter: SpanExporter) -> TracerProvider:
    """Trace `service` into `exporter`.

    The exporter has no default on purpose. The engine must not share a collector with the
    services, because its traces would reveal who attacks.
    """
    provider = TracerProvider(resource=Resource.create({SERVICE_NAME: service}))
    provider.add_span_processor(BatchSpanProcessor(exporter))
    return provider
