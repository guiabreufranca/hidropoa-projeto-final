# Estado do ALB em 3 de dezembro de 2026

Transcrição dos campos retornados pela AWS CLI durante a validação do ambiente em us-east-1.

| Consulta | Resultado observado |
|---|---|
| DescribeLoadBalancers | hidropoa-alb-1539714264.us-east-1.elb.amazonaws.com, internet-facing |
| DescribeListeners | HTTP, porta 80, ação padrão forward |
| DescribeTargetGroups | hidropoa-frontend-tg, porta 8080, health check /home |
| DescribeTargetHealth | Dois targets distintos na porta 8080, ambos healthy |

O [painel Grafana](grafana-ha.png) também mostrou duas APIs online e dois targets saudáveis. A captura registra a operação normal do serviço.
