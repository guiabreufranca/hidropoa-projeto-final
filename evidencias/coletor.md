# Execução do coletor meteorológico

**Origem:** container `hidropoa-collector` na EC2 principal.  
**Período da amostra:** 3 e 4 de dezembro de 2026, horários em UTC.  
**Consulta:** estado com `docker inspect` e trechos de `docker logs --timestamps` filtrados pelos eventos de coleta e HA.

O processo registrou cinco coletas concluídas, com 216 registros em cada execução. Na consulta de estado, o container estava em execução e seu contador de reinícios era zero. As últimas cinco mensagens indicam espera pelo intervalo configurado. O teste de troca de instância deve ser demonstrado por um evento em que a secundária assume a coleta.

```text
Estado=running | Reinicios=0

2026-12-03T17:16:12.444804475Z COLETA_CONCLUIDA: 216 registros
2026-12-03T18:16:23.393493026Z COLETA_CONCLUIDA: 216 registros
2026-12-03T19:16:32.583354987Z COLETA_CONCLUIDA: 216 registros
2026-12-04T11:37:57.588829860Z COLETA_CONCLUIDA: 216 registros
2026-12-04T12:38:05.425787390Z COLETA_CONCLUIDA: 216 registros

2026-12-04T12:53:22.066467611Z COLETOR_HA_AGUARDANDO: intervalo nao atingido
2026-12-04T12:54:23.151654806Z COLETOR_HA_AGUARDANDO: intervalo nao atingido
2026-12-04T12:55:24.246919574Z COLETOR_HA_AGUARDANDO: intervalo nao atingido
2026-12-04T12:56:25.328965881Z COLETOR_HA_AGUARDANDO: intervalo nao atingido
2026-12-04T12:57:26.510317320Z COLETOR_HA_AGUARDANDO: intervalo nao atingido
```
