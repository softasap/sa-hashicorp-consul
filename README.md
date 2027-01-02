sa-hashicorp-consul
===================

[![Build Status](https://github.com/softasap/sa-hashicorp-consul/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-hashicorp-consul/actions?query=workflow%3ACI)


Installs [HashiCorp Consul](https://developer.hashicorp.com/consul) (agent +
CLI) and runs a **single-node server agent** out of the box: the KV store,
service discovery catalog and HTTP API are usable immediately after the role
completes. On Debian/Ubuntu/EL the agent runs under systemd; on Alpine under
openrc.

Licensing note (read before production use)
-------------------------------------------

Consul is distributed under HashiCorp's **Business Source License (BSL 1.1)**
since version 1.15 (2023; previously MPL 2.0). The license is functional for
normal internal use — running agents, service discovery, KV — but restricts
offering Consul itself as part of a competing service-as-a-product offering.
Each version converts to MPL 2.0 four years after release. See
[hashicorp.com/bsl](https://www.hashicorp.com/bsl) for the exact terms.

Version pin (migration note)

The legacy default was `consul_version: 1.4.0` (December 2018). The pin now
tracks the current upstream stable **1.22.7** (checked live against
releases.hashicorp.com on 2026-12-29) and the zip download is verified against
upstream's published `consul_1.22.7_SHA256SUMS`. When bumping `consul_version`
yourself, also update `consul_dist_checksum` from the matching
`consul_<version>_SHA256SUMS` — the molecule verify asserts the installed
version, so a stale pair fails loudly.

Example of usage (all parameters are optional)

Simple

  roles:
    - {
        role: "sa-hashicorp-consul"
      }


Advanced:


  roles:
    - {
        role: "sa-hashicorp-consul",
        consul_version: 1.22.7,
        consul_platform: linux,
        consul_path: /usr/local/bin
      }


What gets deployed

- `consul` binary at `{{ consul_path }}/consul` (default `/usr/local/bin/consul`,
  the legacy location; download checksum-verified);
- dedicated `consul` system user/group;
- agent config at `/etc/consul.d/consul.json` (single-node server:
  `bootstrap_expect: 1`, datacenter `dc1`, KV data under `/var/lib/consul`);
- service unit: systemd (`consul.service`) or openrc (`/etc/init.d/consul`),
  started and enabled.

Set `option_install_consul_agent: false` to restore the legacy binary-only
behavior (no user, config or service is created — just the binary).

Single-node mode note: `bootstrap_expect: 1` elects the lone server as leader
immediately — honest for a single-VM install. For a real cluster, override
`consul_bootstrap_expect` to your quorum size and point `retry_join` (extend
the config template) at the peer nodes; the role's service management stays
the same.

Variables

| name | default | note |
|---|---|---|
| `consul_version` | `1.22.7` | upstream pin (legacy default was `1.4.0`) |
| `consul_platform` | `linux` | os part of the artifact name (amd64 targets) |
| `consul_path` | `/usr/local/bin` | install dir for the binary (legacy var) |
| `consul_dist_url` | releases.hashicorp.com URL | derived from version+platform |
| `consul_dist_checksum` | upstream SUMS sha256 | must match `consul_version` |
| `consul_user` / `consul_group` | `consul` | dedicated service user/group |
| `options_create_consul_user` | `true` | create the dedicated user |
| `consul_config_dir` | `/etc/consul.d` | agent config dir |
| `consul_data_dir` | `/var/lib/consul` | KV + raft data |
| `consul_datacenter` | `dc1` | datacenter name |
| `consul_bind_addr` | `0.0.0.0` | gossip bind (advertises the node's private addr) |
| `consul_client_addr` | `0.0.0.0` | HTTP API bind (reachability for consumers) |
| `consul_http_port` | `8500` | HTTP API port |
| `consul_server` | `true` | run agent in server mode |
| `consul_bootstrap_expect` | `1` | quorum size (1 = single-node leader election) |
| `option_install_consul_agent` | `true` | `false` = legacy binary-only behavior |

Ports (defaults): gossip LAN/WAN 8301/8302, RPC 8300, HTTP API 8500, DNS 8600.

Quick check after deploy:

```bash
consul members            # node listed, alive
consul kv put foo bar && consul kv get foo
curl -s 127.0.0.1:8500/v1/status/leader
```

Testing (molecule)

```bash
poetry install
make molecule-libvirt    # 4-platform KVM matrix: rocky9, ubuntu2404, debian13, alpine319
make molecule-docker     # CI suite: ubuntu2404 + ubuntu2604 containers
```

The molecule verify performs a real KV round-trip through the agent's HTTP
API (`consul kv put molecule/gold <unique>` then `consul kv get` asserts the
exact payload), checks `consul members` lists the local node with gossip
alive, asserts a leader is elected, the API listener is bound on 8500, the
installed version matches the pin and the rendered config reflects templated
vars — plus service running+enabled asserts (systemd; openrc on alpine).

box-example

```bash
cd box-example
./init_galaxy.sh          # galaxy install of the role
./bootstrap.sh            # python3 + ansible on a fresh debian/ubuntu box
BOX_ADDRESS=10.0.0.5 ./provision_box.sh
```

Copyright and license
---------------------

Code licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) or the [MIT License] (http://opensource.org/licenses/MIT).

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)
