# 10 — Resource exchange and institutional cooperation

Resource Exchange extends Kompendio's discovery and Konstruct's project coordination into actual, authorized use of scientific and technical resources. It is not a social marketplace, a second platform registry or an inventory authority. The offer is a scoped operational object linked to a custodian and, where applicable, a Kompendio platform. Examples: instrument session, analytical service, remote HPC allocation, lab access, fabrication capacity and supervised training.

## Offer and request

An offer declares resource type, capability, limitations, access mode, allowed requester classes, location/remote mode at disclosure-appropriate precision, available interval or scheduling endpoint, operator requirements, data handling, cost/units where authorized, cancellation and agreement requirements. A request names project, purpose, time window, estimated load, requested data access, required training and safety constraints. No sensitive facility details in public listings. Availability is a dated owner observation, not a reservation.

## Authorization and scheduling

1. Resolve actor and project; check cross-institution agreement and custodian authority.
2. Submit request for custodian assessment, independent approval where required and policy evaluation. Decision and obligations are scoped to exact request revision.
3. Request authoritative scheduler reservation using idempotency and concurrency controls. If scheduler is external, its receipt is sole booking authority. Katalyse only owns a calendar if the custodian explicitly assigns it.
4. At execution, re-evaluate access validity, training, resource readiness, cancellation, and data policy. A booking does not authorize physical operation or bypass custodian interlock.
5. Record actual use, incident or cancellation and release resource. Capture only permitted evidence. Reconcile partial outcomes and disputed costs with owner.

Exclusive local schedules use transaction-protected interval exclusion constraints; shared capacity uses atomic capacity accounting. Timezone and daylight-saving conversions are explicit. Cancel requests remain pending until scheduler confirms. If an external owner cannot provide idempotent reservation or conflict resolution, keep manual workflow and do not automate booking.

## Federation

Institutions retain local identity trust, policy authority, equipment ownership and datasets. Agreements define parties, scope, validity, contact/approval path, obligations, retention, intellectual property, data residency, liability and termination. Katalyse stores references and applicable policy bindings, not a legal agreement authoring or payment system. Cross-institution sharing is opt-in and revocable. If one institution disconnects, authorized local work can continue with already-held material under policy; restricted remote content reports unavailable.

## Outcome evidence

Link resource usage to actual work outputs and optional capability/dependency observations. Record whether the collaboration delivered mere access, repeated operation, maintenance knowledge, independent validation or transferable mastery. Do not infer institutional autonomy from resource utilization alone. The observatory is evidence-based and not a resource ranking or funding allocation engine.
