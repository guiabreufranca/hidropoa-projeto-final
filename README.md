# HidroSul • implantação HidroPOA na AWS

Projeto final de Arquiteturas de Computação em Nuvem. O HidroSul reúne previsões meteorológicas, dados de reservatórios e inscrições em alertas para cidades do Rio Grande do Sul. HidroPOA é o nome da implantação na AWS Academy.

**Equipe:** Emílio de Oliveira, Guilherme de Abreu França e Bruno Daniel da Silva.

**Demonstração:** com o Learner Lab ativo, abra o [site pelo ALB](http://hidropoa-alb-1539714264.us-east-1.elb.amazonaws.com/home). O painel Grafana é apresentado por conexão local à EC2 principal.

## Material da disciplina

| Item | Material |
|---|---|
| 0. Responsabilidades | [Matriz RACI](documentacao/05-matriz-raci.pdf) |
| 1. Arquitetura | [Desenho editável](arquitetura/hidropoa.drawio) · [Arquitetura e fluxos](documentacao/02-arquitetura-e-fluxos.pdf) · [Requisitos](documentacao/01-cenario-e-requisitos.pdf) |
| 2. Aplicação | [Frontend implantado](implantacao/hidrosul-frontend) · [API implantada](implantacao/hidrosul-api) · [Coletor](implantacao/infrastructure/collector) · [Lambda](implantacao/infrastructure/lambda) · [Microsserviços e mensageria](documentacao/03-microsservicos-e-mensageria.pdf) |
| 3. Infraestrutura como código | A configuração Terraform da implantação está pendente de inclusão. |
| 4. Logs ou eventos da aplicação | Pendente de inclusão de um registro de execução do coletor ou da Lambda. [Validação complementar do ALB](evidencias/alb.md) |
| 5. Dashboard real | [Grafana • Alta Disponibilidade](evidencias/grafana-ha.png) |
| 6. Apresentação e demo | [Slides em PDF](apresentacao/HidroSul.pdf) · [Roteiro](documentacao/06-roteiro-apresentacao.pdf) |

## Fluxo e disponibilidade

O navegador acessa o ALB por HTTP. O grupo de destino encaminha para o Nginx na porta 8080 das duas EC2, em zonas distintas. O Nginx serve o frontend e encaminha as chamadas de API para a FastAPI. A API e o coletor utilizam PostgreSQL no RDS Multi-AZ. No fluxo de notificações documentado, a SQS recebe o evento, a Lambda processa a mensagem e o SNS encaminha o aviso por e-mail. A apresentação distingue o disparo de teste das regras hidrológicas propostas.

O [relatório de HA](documentacao/04-alta-disponibilidade-e-escalabilidade.pdf) descreve os ensaios de retirada de um target do ALB, parada do processo coletor e failover do RDS. Auto Scaling e Redis são evoluções propostas. As integrações hidrológicas dependem da disponibilidade das fontes externas.

## Observabilidade e demonstração

O painel combina indicadores das APIs coletados pelo Prometheus com a contagem de targets saudáveis do ALB no CloudWatch. A captura mostra a principal e a secundária online. A ingestão atual de logs pelo Loki/Alloy ainda precisa de validação na implantação usada na aula.

![Dashboard com duas APIs online e dois targets saudáveis](evidencias/grafana-ha.png)

**Atualização para a apresentação:** os PDFs preservam a versão original do grupo. Nos slides 17 e 18 e nos documentos anteriores, substitua o endereço da demonstração pelo link no início deste README. A consulta de 3 de dezembro identificou o target group `hidropoa-frontend-tg`, a porta 8080 e o health check `/home`. Os rótulos de zona da principal e da secundária divergem entre os slides e o painel. Confirme a associação das instâncias antes da demo. O acesso público demonstrado utiliza o ALB em HTTP.

## Obter o código

```bash
git clone --recurse-submodules https://github.com/guiabreufranca/hidropoa-projeto-final.git
```

A pasta [implantacao](implantacao) contém os 84 arquivos selecionados na EC2 em 4 de dezembro de 2026, incluindo os quatro arquivos Compose, o esquema SQL, as regras do coletor e o provisionamento do Grafana e do Prometheus. O favicon e o diretório de assets foram complementados a partir da revisão do frontend indicada no submódulo. Os submódulos em `aplicacao` preservam as revisões de origem.

Os serviços recebem as credenciais de arquivos locais como `.env` e `grafana-admin.env`. O Compose do coletor referencia a imagem `hidropoa-rebuild-api`, gerada pelo Compose da aplicação com o nome de projeto `hidropoa-rebuild`.

[Documentação completa em PDF](documentacao/HidroSul-documentacao-completa.pdf)
