# Tech@Home Climate

Read-only Home Assistant custom integration for automatic HVAC monitoring by configurable system rather than by room.

**Version:** 1.0.1 · **State:** Stable · **Declared minimum:** Home Assistant 2026.11.0 · **License:** MIT

## Português

### Apresentação e funcionalidades

Tech@Home Climate agrega entidades `climate` em sistemas configuráveis, como Piso Radiante, Ventiloconvectores, Ar Condicionado ou Radiadores. Estes nomes são apenas exemplos: o integrador define livremente o nome, etiqueta, ícone, ordem e apresentação de cada sistema.

| Exemplo em português | English example |
|---|---|
| Piso Radiante | Underfloor Heating |
| Ventiloconvectores | Fan Coil Units |
| Ar Condicionado | Air Conditioning |
| Radiadores | Radiators |

A integração é exclusivamente de monitorização. Não chama serviços nem envia comandos de controlo aos equipamentos de climatização.

Principais funcionalidades:

- Config Flow para uma única entrada de configuração e Options Flow para gerir sistemas;
- identificador UUID persistente por sistema, independente do nome apresentado;
- descoberta dinâmica de entidades `climate` através de etiquetas nativas;
- distinção explícita entre HVAC Mode e HVAC Action;
- contagem de zonas ativas, em espera, desligadas, indisponíveis ou com atividade desconhecida;
- deteção de aquecimento, arrefecimento, desumidificação, ventilação, descongelação e pré-aquecimento reportados;
- diagnóstico de etiquetas inexistentes ou em conflito;
- integração automática opcional com Tech@Home Home Card V0.2.4.

### Instalação através do HACS

1. No HACS, abra **Repositórios personalizados**.
2. Introduza `https://github.com/techathome21/techathome-climate` e selecione **Integration**.
3. Instale **Tech@Home Climate** e reinicie o Home Assistant.
4. Aceda a **Definições → Dispositivos e Serviços → Adicionar integração** e selecione **Tech@Home Climate**.

O repositório inclui metadados HACS e é validado estruturalmente pelo workflow HACS, mas não pertence ao catálogo oficial HACS. A instalação desta release como repositório personalizado permanece por confirmar num Home Assistant real no LAB.

### Instalação manual, atualização e rollback

Copie `custom_components/techathome_climate` para `/config/custom_components/techathome_climate`, reinicie o Home Assistant e adicione a integração pela interface. Para atualizar, crie uma cópia de segurança, substitua a pasta e reinicie o Core. Para rollback, restaure a pasta anterior e a cópia da entrada de configuração, se necessário, e reinicie. Não existe configuração YAML.

### Config Flow e Options Flow

Adicione a integração uma única vez. Crie primeiro as etiquetas nativas que identificarão os sistemas e aplique-as diretamente às entidades `climate`, não aos dispositivos.

Em **Tech@Home Climate → Configurar**:

1. escolha **Adicionar sistema**;
2. defina o nome, a etiqueta, o ícone, se pretende mostrar o contador de zonas ativas e a ordem de apresentação;
3. repita para todos os sistemas;
4. escolha **Guardar alterações**.

Use **Editar sistema** ou **Remover sistema** para manter a configuração. As alterações ficam preparadas até escolher **Guardar alterações**, momento em que a entrada é recarregada. O ID interno do sistema não muda quando o nome é editado. O ID da etiqueta sobrevive a uma alteração de nome da etiqueta; se a etiqueta for eliminada, selecione uma nova.

Não associe simultaneamente uma entidade master/grupo e as suas zonas constituintes. Uma entidade com etiquetas de mais de um sistema configurado é excluída de todos os sistemas envolvidos e indicada como conflito. Entidades desativadas são ignoradas.

### HVAC Mode e HVAC Action

HVAC Mode (`heat`, `cool`, `heat_cool`, `auto`, `dry`, `fan_only` ou `off`) representa o modo selecionado. HVAC Action representa atividade térmica efetivamente reportada (`heating`, `cooling`, `drying`, `fan`, `defrosting` ou `preheating`). A integração não infere consumo ou atividade a partir do modo.

- `off` prevalece sobre uma ação antiga reportada pela entidade;
- `idle` em modo `heat` produz “Aquecimento em espera”;
- `idle` em modo `cool` produz “Arrefecimento em espera”;
- diferentes modos ou atividades produzem estados mistos;
- uma ação ausente ou desconhecida conta em `unknown_action`, não como aquecimento ou arrefecimento;
- estados fora dos modos suportados contam como `unavailable`;
- `active` é apenas atividade HVAC reportada, não uma medição energética independente.

O sensor binário de atividade fica ativo quando existe atividade confirmada, inativo quando todas as zonas estão conhecidas e sem atividade, e desconhecido quando a evidência está incompleta devido a atividade desconhecida, indisponibilidade, conflito ou etiqueta em falta.

### Contrato de sensores e atributos

Cada sistema cria 16 sensores e um sensor binário. O Entity ID usa o UUID persistente do sistema:

```text
sensor.techathome_climate_<system_id>_<metric>
binary_sensor.techathome_climate_<system_id>_active
```

Métricas: `total`, `enabled`, `active`, `heating`, `cooling`, `drying`, `fan`, `defrosting`, `preheating`, `idle`, `off`, `unavailable`, `unknown_action`, `mode`, `status` e `availability_percentage`.

`total = enabled + off + unavailable`. `enabled` inclui zonas ativas, em espera e com ação desconhecida. `mode` é o modo das zonas ligadas, `mixed` quando diferem, `off` quando apenas existem zonas desligadas e `unknown` quando não há evidência suficiente. Os estados textuais de `status` permanecem em português.

Atributos: `scope`, `system_id`, `system_name`, `label_id`, `icon`, `show_active_count`, `order`, `tone`, `label_missing`, `conflicts` e `members`. Descubra sistemas através destes atributos; não adivinhe Entity IDs.

### Tech@Home Home Card V0.2.4

Ative `climate_auto: true`. O Home Card descobre sistemas pelos atributos, apresenta nome, ícone, estado agregado e contador opcional, ordena por `order` e permite um Navigation Path por `system_id`. Sistemas vazios sem erro são ocultados; etiquetas em falta e conflitos permanecem visíveis como diagnóstico. A configuração manual anterior continua guardada e volta a ser usada ao desativar o modo automático.

### Diagnóstico e limitações conhecidas

Confirme que as etiquetas existem e estão aplicadas diretamente às entidades corretas. Verifique `label_missing`, `conflicts`, `members`, `unknown_action`, `unavailable` e `availability_percentage`. Procure `techathome_climate` nos registos e recarregue a integração após alterações inesperadas.

A instalação real através do HACS, todo o ciclo de vida de etiquetas e sistemas, reinícios, conflitos em ambiente real, instalações maiores e testes automatizados completos dentro do Home Assistant não foram todos verificados. A versão mínima declarada é uma baseline proposta. Consulte [CHANGELOG.md](CHANGELOG.md), [RELEASE_NOTES.md](RELEASE_NOTES.md), [LAB_TEST_PLAN.md](LAB_TEST_PLAN.md) e [LAB_VALIDATION_1.0.0.md](LAB_VALIDATION_1.0.0.md).

### Licença

Tech@Home Climate é distribuído sob a [licença MIT](LICENSE).

## English

### Overview and features

Tech@Home Climate aggregates `climate` entities into configurable systems such as Underfloor Heating, Fan Coil Units, Air Conditioning, or Radiators. These are examples only: the installer freely defines each system's name, label, icon, display order, and presentation.

The integration is strictly monitoring-only. It does not call services or send control commands to HVAC equipment.

Key features:

- Config Flow for one configuration entry and Options Flow for system management;
- persistent UUID per system, independent of its display name;
- dynamic `climate` entity discovery through native labels;
- explicit distinction between HVAC Mode and HVAC Action;
- counts for active, idle, off, unavailable, and unknown-activity zones;
- reported heating, cooling, drying, fan, defrosting, and preheating activity;
- missing-label and label-conflict diagnostics;
- optional automatic integration with Tech@Home Home Card V0.2.4.

### HACS installation

1. In HACS, open **Custom repositories**.
2. Enter `https://github.com/techathome21/techathome-climate` and select **Integration**.
3. Install **Tech@Home Climate** and restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration** and select **Tech@Home Climate**.

The repository includes HACS metadata and is structurally validated by the HACS workflow, but it is not part of the default HACS catalog. Installing this release as a custom repository on a real Home Assistant instance remains a LAB verification step.

### Manual installation, update, and rollback

Copy `custom_components/techathome_climate` to `/config/custom_components/techathome_climate`, restart Home Assistant, and add the integration in the UI. Before updating, create a backup, replace the directory, and restart Core. To roll back, restore the previous directory and configuration-entry backup if needed, then restart. There is no YAML configuration.

### Config Flow and Options Flow

Add the integration once. First create native labels for the systems and apply them directly to `climate` entities, not devices.

Under **Tech@Home Climate → Configure**:

1. choose **Add system**;
2. set its name, label, icon, optional active-zone count, and display order;
3. repeat for every system;
4. choose **Save changes**.

Use **Edit system** or **Remove system** to maintain the configuration. Changes are staged until **Save changes**, when the entry reloads. A system's internal ID survives display-name edits. A label ID survives label renaming; select a replacement if the label is deleted.

Do not label both a master/group entity and its constituent zones. An entity carrying labels from multiple configured systems is excluded from all affected systems and reported as a conflict. Disabled entities are ignored.

### HVAC Mode and HVAC Action

HVAC Mode (`heat`, `cool`, `heat_cool`, `auto`, `dry`, `fan_only`, or `off`) is the selected operating mode. HVAC Action is reported thermal activity (`heating`, `cooling`, `drying`, `fan`, `defrosting`, or `preheating`). The integration does not infer energy use or activity from mode.

- `off` overrides a stale action;
- `idle` in `heat` becomes heating standby;
- `idle` in `cool` becomes cooling standby;
- different modes or activities produce mixed states;
- missing or unknown action counts as `unknown_action`, not heating or cooling;
- unsupported states count as `unavailable`;
- `active` is reported HVAC activity, not an independent energy measurement.

The activity binary sensor is on for confirmed activity, off when all zones are known and inactive, and unknown when evidence is incomplete because of unknown action, unavailability, conflicts, or a missing label.

### Sensor and attribute contract

Each system creates 16 sensors and one binary sensor. Entity IDs use the persistent system UUID:

```text
sensor.techathome_climate_<system_id>_<metric>
binary_sensor.techathome_climate_<system_id>_active
```

Metrics are `total`, `enabled`, `active`, `heating`, `cooling`, `drying`, `fan`, `defrosting`, `preheating`, `idle`, `off`, `unavailable`, `unknown_action`, `mode`, `status`, and `availability_percentage`.

`total = enabled + off + unavailable`. `enabled` includes active, idle, and unknown-action zones. `mode` is the mode of enabled zones, `mixed` when they differ, `off` when only off zones exist, and `unknown` when evidence is insufficient. Textual `status` values remain Portuguese.

Attributes are `scope`, `system_id`, `system_name`, `label_id`, `icon`, `show_active_count`, `order`, `tone`, `label_missing`, `conflicts`, and `members`. Discover systems through attributes; do not guess Entity IDs.

### Tech@Home Home Card V0.2.4

Enable `climate_auto: true`. Home Card discovers systems through attributes, presents the configured name and icon, aggregate status, and optional count, orders by `order`, and supports a Navigation Path per `system_id`. Empty systems without an error are hidden; missing labels and conflicts remain visible as diagnostics. Previous manual configuration is preserved and becomes active again when automatic mode is disabled.

### Diagnostics and known limitations

Verify that labels exist and are applied directly to the intended entities. Inspect `label_missing`, `conflicts`, `members`, `unknown_action`, `unavailable`, and `availability_percentage`. Search logs for `techathome_climate` and reload the integration after unexpected changes.

Real HACS installation, the complete system/label lifecycle, restarts, live conflict behavior, larger installations, and full automated Home Assistant integration tests have not all been verified. The declared minimum version is a proposed baseline. See [CHANGELOG.md](CHANGELOG.md), [RELEASE_NOTES.md](RELEASE_NOTES.md), [LAB_TEST_PLAN.md](LAB_TEST_PLAN.md), and [LAB_VALIDATION_1.0.0.md](LAB_VALIDATION_1.0.0.md).

### License

Tech@Home Climate is distributed under the [MIT License](LICENSE).
