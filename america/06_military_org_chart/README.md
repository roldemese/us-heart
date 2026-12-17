# 6. The armed forces, as an org chart

Who is in charge of whom, under civilian control. Not where forces are, and not what they are doing.

The president is commander in chief. That is the top of the chart. The chain of command below that, the department, the services, the combatant commands, and the Guard are the existing military draft.

## Publish

Organization names, parent links, echelon, service, statutory basis, the crisis explainer, and the legal backbone.

| Read | File |
|---|---|
| Public columns only (502 rows) | [orgs_public.csv](orgs_public.csv) |
| How the projection is made | [project_orgs.py](project_orgs.py) |
| Rendered tree | [military_tree.md](../../military/military_tree.md) |
| Who commands in a crisis | [who_commands_in_a_crisis.md](../../military/who_commands_in_a_crisis.md) |
| Statutes the chart rests on | [legal_backbone.md](../../military/legal_backbone.md) |
| Rules for the whole military draft | [military/README.md](../../military/README.md) |
| USA.gov, combatant commands, title only | [unified combatant commands](https://www.usa.gov/agencies/unified-combatant-commands) |

`orgs_public.csv` copies `id`, `parent_id`, `name`, `echelon`, `service`, `type`, `legal_basis`, `status`, and `parent_check` from `military/orgs.csv`. Echelon labels are copied as they stand. This pass does not regrade units. On this tree, `parent_check` is yes on 458 rows, implied on 33, unchecked on 9, and n/a on 2. The December 9, 2026 parent calls are in the chart: AFSPACE is an alternate designation of First Air Force (AFNORTH and AFSPACE); the 25th Infantry Division stays under I Corps with parent link implied; Eighth Army stays under the Army root. A 2023 USARPAC brochure places Eighth Army under USARPAC, and that conflicts with the "less the Korean Peninsula" wording on army.mil/organization.

`project_orgs.py` reads only `orgs.csv`. Run it again if that source changes. It does not pull installations, and it does not change echelon labels.

Top-level leader seats are a separate projection, [leaders_public.csv](leaders_public.csv). `project_leaders.py` checks that file and does not write the military map. The seats are the President, the Secretary of Defense, the Joint Chiefs, the service chiefs, and the combatant commanders. A holder is named only when an official page read on 2026-12-09 names that person. Deputies, senior enlisted advisors, and unit-level personnel are not in the file. Current as of December 9, 2026. The same names, with the succession line and the Cabinet, are in [OFFICEHOLDERS.md](../OFFICEHOLDERS.md).

## Do not publish from this view

- `installations.csv`
- Armory counts in `guard_status_by_state.csv`
- The `hq` column, notes, and raw saved pages
- Deployments, ship positions, readiness, or movements
- Names from `leaders.csv`. The `USA` command does not open that file. Top-level seats are projected separately in `leaders_public.csv`

`round3_parent_check.md` is not in this tree. A claim that depends on it is **UNVERIFIED**.

The linked tree and crisis explainer are the existing drafts. They were not rewritten here. Top-level officeholders for this view are the later check in [OFFICEHOLDERS.md](../OFFICEHOLDERS.md).
