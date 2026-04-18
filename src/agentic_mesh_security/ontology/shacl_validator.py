"""Part of the OntoArc enterprise ontology toolkit."""

from rdflib import Graph
from rdflib.namespace import SH
from pyshacl import validate


class SHACLValidator:
    """Runs SHACL validation and returns concise human-readable violations."""

    def __init__(self, shacl_graph: Graph, ontology_graph: Graph):
        self.shacl_graph = shacl_graph
        self.ontology_graph = ontology_graph

    def validate_graph(self, data_graph: Graph) -> tuple[bool, list[str]]:
        """Executes SHACL validation and extracts violation messages."""
        conforms, report_graph, _ = validate(
            data_graph=data_graph,
            shacl_graph=self.shacl_graph,
            ont_graph=self.ontology_graph,
            inference="rdfs",
            abort_on_first=False,
            meta_shacl=False,
            allow_infos=False,
            allow_warnings=False,
        )
        if conforms:
            return True, []

        messages: list[str] = []
        for _, _, msg in report_graph.triples((None, SH.resultMessage, None)):
            messages.append(str(msg))
        if not messages:
            for _, _, obj in report_graph.triples((None, None, None)):
                if "BLOCKED" in str(obj):
                    messages.append(str(obj))
        return False, sorted(set(messages)) or ["SHACL validation failed without explicit message."]
