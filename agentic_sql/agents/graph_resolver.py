import networkx as nx
from agentic_sql.models.schemas import Relationship, SchemaContext
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class GraphResolver:
    def resolve_join_path(self, schema_context: SchemaContext, required_tables: list[str]) -> list[Relationship]:
        logger.info("Resolving join path for required_tables=%s", required_tables)
        graph = nx.Graph()
        rel_map: dict[tuple[str, str], Relationship] = {}
        for r in schema_context.relationships:
            graph.add_edge(r.left_table, r.right_table, weight=1.0 / max(r.confidence, 0.01))
            rel_map[(r.left_table, r.right_table)] = r
            rel_map[(r.right_table, r.left_table)] = Relationship(
                left_table=r.right_table,
                left_column=r.right_column,
                right_table=r.left_table,
                right_column=r.left_column,
                confidence=r.confidence,
                source=r.source,
            )

        if not required_tables:
            logger.info("No required tables provided for join resolution")
            return []
        base = required_tables[0]
        joins: list[Relationship] = []
        seen: set[tuple[str, str, str, str]] = set()
        for table in required_tables[1:]:
            if base not in graph or table not in graph:
                continue
            try:
                path = nx.shortest_path(graph, base, table, weight="weight")
            except nx.NetworkXNoPath:
                logger.warning("No join path found from %s to %s", base, table)
                continue
            for a, b in zip(path, path[1:]):
                rel = rel_map.get((a, b))
                if not rel:
                    continue
                key = (rel.left_table, rel.left_column, rel.right_table, rel.right_column)
                if key not in seen:
                    joins.append(rel)
                    seen.add(key)
        logger.info("Join resolution completed: joins=%s", len(joins))
        return joins
