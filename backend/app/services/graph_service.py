from typing import Any, Dict, List
import networkx as nx
from sqlalchemy.orm import Session
from app.models.models import Skill, SkillDependency, UserSkill


def build_skill_nx_graph(db: Session) -> nx.DiGraph:
    """Build a directed acyclic graph where edge (prereq -> skill) means prereq unlocks skill."""
    g = nx.DiGraph()
    skills = db.query(Skill).all()
    for s in skills:
        g.add_node(
            s.id,
            name=s.name,
            slug=s.slug,
            category=s.category,
            difficulty_level=s.difficulty_level,
            description=s.description,
        )
    deps = db.query(SkillDependency).all()
    for d in deps:
        if d.prerequisite_id in g.nodes and d.skill_id in g.nodes:
            g.add_edge(d.prerequisite_id, d.skill_id)
            if not nx.is_directed_acyclic_graph(g):
                g.remove_edge(d.prerequisite_id, d.skill_id)
    return g


def get_user_skill_graph(user_id: int, db: Session) -> Dict[str, Any]:
    """Return interactive React Flow nodes & edges + topological learning sequence."""
    g = build_skill_nx_graph(db)
    user_skills = {
        us.skill_id: us
        for us in db.query(UserSkill).filter(UserSkill.user_id == user_id).all()
    }

    # Compute layered x/y coordinates by topological generation
    generations = list(nx.topological_generations(g)) if g.number_of_nodes() > 0 else []
    positions: Dict[int, Dict[str, int]] = {}
    for layer_idx, layer_nodes in enumerate(generations):
        sorted_nodes = sorted(layer_nodes, key=lambda nid: g.nodes[nid]["category"])
        for row_idx, nid in enumerate(sorted_nodes):
            positions[nid] = {
                "x": layer_idx * 270 + 40,
                "y": row_idx * 120 + 40,
            }

    nodes: List[Dict[str, Any]] = []
    for nid, attrs in g.nodes(data=True):
        us = user_skills.get(nid)
        prereq_ids = list(g.predecessors(nid))
        prereq_names = [g.nodes[pid]["name"] for pid in prereq_ids]
        missing_prereqs = [
            g.nodes[pid]["name"]
            for pid in prereq_ids
            if pid not in user_skills or user_skills[pid].level < 40
        ]
        status = "missing"
        level = 0
        verification = "unverified"
        if us:
            level = us.level
            verification = us.verification_status
            if us.verification_status in ("assessment_verified", "project_demonstrated") and us.level >= 65:
                status = "verified"
            elif us.level >= 40:
                status = "in_progress"
            else:
                status = "beginner"

        nodes.append(
            {
                "id": str(nid),
                "skill_id": nid,
                "name": attrs["name"],
                "category": attrs["category"],
                "difficulty_level": attrs["difficulty_level"],
                "description": attrs["description"],
                "level": level,
                "verification_status": verification,
                "status": status,
                "prerequisites": prereq_names,
                "missing_prerequisites": missing_prereqs,
                "unlocked": len(missing_prereqs) == 0,
                "position": positions.get(nid, {"x": 50, "y": 50}),
            }
        )

    edges: List[Dict[str, Any]] = []
    for src, dst in g.edges():
        edges.append(
            {
                "id": f"e-{src}-{dst}",
                "source": str(src),
                "target": str(dst),
                "source_name": g.nodes[src]["name"],
                "target_name": g.nodes[dst]["name"],
            }
        )

    # Recommended next skills: missing/low-level skills whose prerequisites are satisfied
    recommended_next = [
        {
            "skill_id": n["skill_id"],
            "name": n["name"],
            "category": n["category"],
            "reason": "All prerequisites satisfied" if n["unlocked"] else f"Requires: {', '.join(n['missing_prerequisites'])}",
            "unlocked": n["unlocked"],
        }
        for n in nodes
        if n["level"] < 65
    ]
    recommended_next.sort(key=lambda x: (not x["unlocked"], x["name"]))

    topo_order = [g.nodes[nid]["name"] for nid in nx.topological_sort(g)] if g.number_of_nodes() > 0 else []

    return {
        "nodes": nodes,
        "edges": edges,
        "recommended_next": recommended_next[:6],
        "topological_sequence": topo_order,
        "stats": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "verified_count": sum(1 for n in nodes if n["status"] == "verified"),
            "in_progress_count": sum(1 for n in nodes if n["status"] in ("in_progress", "beginner")),
            "missing_count": sum(1 for n in nodes if n["status"] == "missing"),
        },
    }
