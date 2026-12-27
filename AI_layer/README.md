# Cyber Squad — experimental graph analysis

Research code associated with the academic SIH prototype. `graph_features.py` and `temporal_analysis.py` extract graph and time features; `link_prediction.py` implements heuristic association scoring; `explanation.py` generates explanations; `ai_service.py` combines those steps. The optional Neo4j dependency is listed in `requirements.txt`.

This experimental module is not wired into the tested [integrated local demo](../local_demo/README.md), and a live Neo4j workflow has not been verified. Scores are not trained or calibrated predictions of guilt or criminality. Use fictional research examples only, never for decisions about real people. The working demo deliberately displays only explicitly saved case-to-evidence links.
