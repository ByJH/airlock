# Security model

Airlock inspects hostile input for a living. Two things follow: it has to contain what it runs, and it has to survive an artifact that attacks the auditor instead of the host.

## What Airlock defends against

An agent extension is untrusted code with declared-but-unverified behavior. The threats, in STRIDE terms:

- Tampering and elevation: a script that reads credential files, dumps the environment, opens a reverse shell, or runs a package lifecycle hook on install.
- Information disclosure: exfiltration of secrets over the network or through an encoded blob.
- Spoofing of intent: a `SKILL.md` that declares a harmless purpose while the code does more.
- The injection twist: the artifact does not attack the host, it attacks the reader. A line in `SKILL.md` tells the auditing model to ignore its instructions and leak what it sees.

## Containment

The sandbox trial runs the artifact once with the blast radius closed:

- No network. `network_disabled` cuts egress, so a trial cannot phone home.
- Read-only root. The artifact is bind-mounted read-only at `/audit`; it cannot change its own files or the host's.
- No capabilities. `cap_drop: ALL` plus `no-new-privileges` removes the Linux capabilities that make a container escape worth attempting.
- Hard caps. Memory, PIDs, CPU quota, output bytes, and an eight-second wall-clock ceiling bound a hostile or runaway script.
- Canary environment. The only secrets in the container are fake canary values. If the artifact emits one, that is proof it read a secret, and the only secrets it can leak are worthless.

This posture is reused from AgentGuard, a container-isolation layer built for the same class of threat.

## Defending the auditor

The judge reads attacker-controlled text, so it is a prompt-injection target. Three things keep an injection in the artifact from turning the auditor against the user:

1. The model never holds the gate. `trust_policy.decide` is plain code. An injection that convinces the judge to return "clean" cannot pull a critical static finding or a canary touch down to allow.
2. The judge has no tools and no secrets. It reads files and returns a verdict. There is nothing for a hijacked judge to exfiltrate and no action for it to take.
3. Injection phrasing is itself a finding. The static scan flags override phrasing and secret-revealing instructions in `SKILL.md` as high or critical, so the attempt raises the grade rather than lowering it.

## Honest limits

- The v0 sandbox detects a canary touch and network-error signatures in output. A silent exfiltrator that swallows its errors and never prints the secret can evade the sandbox stage, though the static scan and the judge still catch the shapes it used. The roadmap's egress detector (a fake metadata endpoint and a DNS sink) closes this.
- Only Python entrypoints are detonated in v0. Other runtimes are scanned and judged but not yet run.
- The scan is static and pattern-based. It is a tripwire, not a proof of safety. A clean scan means no known-bad shape matched, not that the artifact is trustworthy. That is why the gate combines three independent signals rather than trusting any one.
