// English UI text. Same shape as tr.ts (Turkish is the source; content/index.ts checks the shape).
// Facts carry a source link and the date they were checked (thesis rule: no unverified facts).
import type { Progress } from "./tr";

export { CHECKED_ON, PARTITION_FAULTS, UPGRADE_FAULTS, BACKUP_FAULTS, NOT_FOR_PERCONA_FAULTS, STAGE_ORDER } from "./tr";
export type { Progress } from "./tr";

export const SOURCES = {
  cnpgFailover: {
    label: "CNPG failover documentation (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md",
  },
  cnpgInstanceManager: {
    label: "CNPG instance manager documentation (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md",
  },
  cnpgServices: {
    label: "CNPG service management documentation (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/service_management.md",
  },
  cnpgReplication: {
    label: "CNPG replication documentation (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md",
  },
  cnpgMonitoring: {
    label: "CNPG monitoring documentation (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/monitoring.md",
  },
  patroniHa: {
    label: "Patroni source code, ha.py (v4.1.5)",
    url: "https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py",
  },
  chaosMeshPodChaos: {
    label: "Chaos Mesh PodChaos documentation",
    url: "https://github.com/chaos-mesh/website/blob/master/docs/simulate-pod-chaos-on-kubernetes.md",
  },
};

export const NAV = {
  home: "Control panel",
  overview: "Overview",
  experiments: "Experiments",
  compare: "Comparison",
  method: "Aim and method",
  guide: "Guide and status",
  grafana: "Grafana",
  brand: "pgrel · PostgreSQL operator reliability",
  language: "Language",
};

export const FAULTS: Record<string, { label: string; short: string; description: string }> = {
  "primary-pod-kill": {
    label: "Hard-kill the primary pod",
    short: "Hard kill",
    description:
      "The primary server's pod is force-deleted with a grace period of 0 (kubectl delete pod --grace-period=0 --force). Simulates a crash: the old primary cannot shut down cleanly.",
  },
  "primary-pod-delete-graceful": {
    label: "Delete the primary pod gracefully",
    short: "Graceful delete",
    description:
      "The primary server's pod is deleted normally (kubectl delete pod). Like moving a pod during maintenance: the old primary tries to shut down in order.",
  },
  "chaos-pod-kill": {
    label: "Chaos Mesh: kill the primary pod",
    short: "Chaos Mesh pod kill",
    description:
      "Chaos Mesh PodChaos (pod-kill, gracePeriod 0) kills the primary pod. The hard kill done with Chaos Mesh; to show that both methods give the same result.",
  },
  "chaos-partition-peers": {
    label: "Chaos Mesh: cut the primary off from the standbys",
    short: "Network partition (peers)",
    description:
      "With Chaos Mesh NetworkChaos the primary is cut off from the standbys and the operator for the given time (manual management has no operator). It can still reach the Kubernetes API. Application traffic is not cut.",
  },
  "chaos-partition-full": {
    label: "Chaos Mesh: isolate the primary completely (API included)",
    short: "Network partition (full)",
    description:
      "In addition to the peer partition, the primary is cut off from the Kubernetes API; it cannot renew its lease. Application traffic is not cut: the old primary may keep accepting writes. Split-brain test.",
  },
  "node-freeze": {
    label: "Freeze the primary's node (Docker)",
    short: "Node freeze",
    description:
      "The kind node running the primary (a Docker container) is frozen for the given time (docker pause). Everything on the node stops answering at once: like a frozen machine or one that lost its network. Done with Docker because Chaos Mesh has no node shutdown in Kubernetes mode.",
  },
  "minor-upgrade": {
    label: "Operation: minor version upgrade (18.6 → 18.7)",
    short: "Version upgrade",
    description:
      "Not a fault but a maintenance operation. Before every run the cluster is built from scratch with PostgreSQL 18.6; at T0 the image is changed to 18.7. The servers are replaced one by one: standbys first, the primary last. The primary is updated with the target's default method: in-place restart in CNPG, always a switchover in Percona (Patroni), in-place restart in manual management. End (T2): all three servers on 18.7 and ready.",
  },
  "minor-upgrade-switchover": {
    label: "Operation: version upgrade, primary by switchover (CNPG, manual)",
    short: "Version upgrade (switchover)",
    description:
      "The same upgrade, but with a switchover first (CNPG primaryUpdateMethod: switchover, a script in manual management). The primary is not restarted; the most up-to-date standby is promoted first, then the old primary is stopped. Percona already works this way, so this option compares the three targets with the same method.",
  },
  "backup-under-load": {
    label: "Operation: full backup under load",
    short: "Backup under load",
    description:
      "Not a fault but a maintenance operation. Before every run the cluster is built from scratch, the WAL archive is pointed to an empty folder in RustFS and data is loaded. At T0 a full backup is requested while the writer is running (CNPG: Barman Cloud Plugin, Percona: pgBackRest, manual: pg_basebackup). End: backup completed. Measured: backup duration and its effect on write latency.",
  },
  "restore-latest": {
    label: "Disaster: cluster deleted, restored from backup (forced delete)",
    short: "Restore (forced delete)",
    description:
      "The whole cluster is deleted with its pods forced (--grace-period=0 --force) and its disks; then a new cluster is built from the backup and the archived WAL. Like an accidentally deleted cluster. Even a forced delete gives the pods a short shutdown time; the operator may archive the last WAL in that time. Loss = writes that did not reach the archive.",
  },
  "restore-latest-crash": {
    label: "Disaster: sudden crash, restored from backup",
    short: "Restore (sudden crash)",
    description:
      "The same disaster, but before the delete the PostgreSQL processes on every server are frozen at the same moment (kill -STOP). Like a power cut: nobody can archive the last WAL. The loss is the writes after the last archiving; its upper bound is the archiving interval (archive_timeout).",
  },
  "restore-pitr": {
    label: "Operation: return to a point in time (PITR)",
    short: "PITR",
    description:
      "A target time is taken from the server clock, the writer keeps writing for a while, the WAL is sent to the archive; then the cluster is deleted and restored from the backup up to exactly that time. Like going back to before a faulty operation (such as an accidentally dropped table). Check: every write acknowledged before the target must come back, none started after it may come back.",
  },
};

export const TARGETS: Record<string, { label: string; description: string }> = {
  cnpg: {
    label: "CloudNativePG (CNPG)",
    description: "The operator that manages PostgreSQL on Kubernetes. Its own instance manager does the failover; it uses a Kubernetes Lease to become primary.",
  },
  percona: {
    label: "Percona Operator for PostgreSQL",
    description: "Percona's PostgreSQL operator. Patroni does the failover; it keeps the leader key in the Kubernetes API (in an Endpoints object).",
  },
  manual: {
    label: "Manual management (no operator)",
    description: "A plain StatefulSet with the official postgres image. Kubernetes only keeps the pods running. If the primary does not answer, choosing a new primary is a human's job; here a watchdog notices the fault and a runbook script performs the on-call person's steps.",
  },
};

export const STAGES: Record<string, { label: string; description: string }> = {
  reset: { label: "Reset", description: "Operations only: the cluster and its disks are deleted and rebuilt from scratch (for upgrades with the old version; for backups with an empty archive folder, data loading and a base backup if needed). Every run starts from the same state." },
  preflight: { label: "Preflight", description: "Is the cluster healthy? Waits until 3 servers are ready, the primary is known and both replicas follow it. If a replica is left behind, the cluster is rebuilt." },
  prepare_table: { label: "Table setup", description: "The measurement table (write_probe) is created from scratch." },
  warmup: { label: "Warm-up", description: "The writer writes normally for a while before the fault; this is the normal state the outage is compared with." },
  inject_fault: { label: "Fault (T0)", description: "The chosen fault is injected. This moment is T0; all durations are measured from it." },
  failover_watch: { label: "Failover watch", description: "Waits for a new primary, for the cluster to be healthy again and for every replica to follow the primary (T2)." },
  post_fault_writes: { label: "Writes after recovery", description: "After the cluster is healthy the writer writes for a few more seconds." },
  verify: { label: "Verification", description: "Checks whether every acknowledged write is in the table (RPO)." },
  save: { label: "Save", description: "Raw data and summaries are written to the results/ folder." },
  rest: { label: "Rest", description: "Before every repetition (the first included) the cluster rests; so every fault hits a cluster that has been healthy for the same time." },
};

// "How do we measure?" diagram on the start form (components/MeasurementDiagram.tsx).
export const MEASUREMENT = {
  title: "What do we measure, and how?",
  intro:
    "Four parts work together in every run. The writer, the observer and the fault moment (T0) use the same computer's clock, so the durations can be compared directly.",
  actors: [
    { n: "1", name: "Writer", does: "Writes a numbered row every 50 ms (1, 2, 3…). The connection goes to a fixed address (NodePort 15432); the operator routes that address to the current primary.", output: "attempts.csv: start, end and success/failure of every attempt" },
    { n: "2", name: "Fault", does: "After the warm-up, injects the chosen fault into the current primary. This moment is T0.", output: "events.csv: fault_injected, fault_healed" },
    { n: "3", name: "Observer", does: "Asks the cluster every ~0.3 s: who is primary, who is the candidate, how many servers are ready? Writes the changes with their time.", output: "events.csv + operator.log" },
    { n: "4", name: "Verifier", does: "Reads the table when the run ends and compares it with the numbers the writer was told were acknowledged.", output: "summary.json: all metrics" },
  ],
  selectedFault: "Selected fault",
  timelineTitle: "Timeline of one run (schematic, not to scale)",
  lanes: { writer: "Writer", observer: "Observer" },
  marks: {
    warmup: "warm-up",
    t0: "T0 fault",
    firstError: "first error",
    selected: "candidate chosen",
    switched: "new primary",
    t1: "T1 writes back",
    t2: "T2 all ready",
    allReady: "3/3 ready",
  },
  spans: {
    gap: "Longest commit gap",
    rto: "RTO (write) = T1 − T0",
    recovery: "Full recovery = T2 − T0",
  },
  legend: { ok: "successful write", fail: "failed or hanging write" },
  timelineNote:
    "The red area looks different for each fault: with a pod kill writes fail; with a node freeze they hang without an error (RTO cannot see this, the longest commit gap can); with a full network partition the old primary may keep accepting writes for a while (the gap stays small, but the writes may be lost later).",
  verifyTitle: "Verification when the run ends",
  verify: [
    { name: "Lost acknowledged writes (RPO)", how: "Numbers that were acknowledged but are not in the table. The real data loss." },
    { name: "Split-brain writes", how: "Writes acknowledged by the old primary after the new primary took over (evidence of split-brain)." },
    { name: "Ambiguous writes", how: "A write that got an error but is in the table: the connection broke at commit, the client could not know the result." },
  ],
  limits:
    "Resolution: writes every 50 ms, cluster state every ~0.3 s; differences below 1 s are not meaningful. The setup is kind on one computer: the numbers are for comparing the operators under the same conditions. Details: Aim and method page.",
};

export const MILESTONES: Record<string, string> = {
  target_primary_selected: "The operator chose the new primary candidate",
  primary_switched: "New primary in service",
  cluster_healthy: "Cluster healthy again (T2)",
  fault_healed: "Fault ended",
  outage_detected: "Alarm: the failure was noticed",
  runbook_started: "On-call person started the intervention",
  runbook_promoted: "New primary promoted",
  standby_stuck: "A replica does not follow the primary",
  pitr_target: "PITR target time taken",
};

export const STATUS: Record<string, { label: string; icon: string }> = {
  running: { label: "Running", icon: "●" },
  done: { label: "Done", icon: "✓" },
  failed: { label: "Error", icon: "✕" },
  cancelled: { label: "Cancelled", icon: "■" },
  incomplete: { label: "Incomplete", icon: "!" },
};

// Metric glossary: what we measure and why.
export const METRICS: { key: string; label: string; definition: string; why: string }[] = [
  {
    key: "rto_write_s",
    label: "RTO (write)",
    definition: "T1 − T0: time from the fault to the first successful write after the outage.",
    why: "The time the application cannot write to the database is the time the business stops. The main answer to the thesis question 'how fast does it recover?'.",
  },
  {
    key: "outage_window_s",
    label: "Outage window",
    definition: "Time between the last successful write before the outage and the first successful write after it.",
    why: "RTO is measured from the fault. But with a graceful delete the old primary may accept writes for a while longer. The outage window shows the time the writer really could not write.",
  },
  {
    key: "max_commit_gap_s",
    label: "Longest commit gap",
    definition: "From the last successful write before the fault on, the longest time between the completion of two consecutive successful writes.",
    why: "Directly shows the time the application could not make progress, whether it got errors or its request hung. A frozen node does not break the connection; the request waits without an error. The outage window cannot see this, this metric can.",
  },
  {
    key: "first_error_s",
    label: "First error",
    definition: "The moment the writer got its first error after the fault (relative to T0).",
    why: "Shows when the fault reached the application.",
  },
  {
    key: "target_selected_s",
    label: "Candidate chosen",
    definition: "The moment the operator chose the new primary candidate (targetPrimary field in the Cluster status).",
    why: "Separates the time to notice the fault from the time the candidate needs to take over.",
  },
  {
    key: "primary_switched_s",
    label: "Primary changed",
    definition: "The moment the currentPrimary field in the Cluster status shows the new server.",
    why: "The difference between candidate selection and this moment reveals the operator's safety waits (e.g. the primary lease).",
  },
  {
    key: "full_recovery_s",
    label: "Full recovery (T2)",
    definition: "Time until the cluster is healthy again, 3 of 3 servers are ready and both replicas follow the primary. In experiments before 2026-12-20 it was not checked whether the replicas follow.",
    why: "Even when writes are back, redundancy may not be; T2 is the moment the cluster is ready for the next fault.",
  },
  {
    key: "healthy_reported_s",
    label: "Looked healthy",
    definition: "The moment the cluster is 'healthy' according to its own status.",
    why: "If it is earlier than T2, a replica was not yet following the primary while the cluster looked fine.",
  },
  {
    key: "replica_stuck",
    label: "Replica left behind",
    definition: "A replica does not follow the primary even 180 s after the cluster looked healthy. T2 stays empty in this run.",
    why: "Such a cluster is not ready for the next fault, but looks fine from outside. In campaign-02 it was seen in 10 of the 10 CNPG node-freeze runs.",
  },
  {
    key: "lost_before_crash_s",
    label: "Time span of the loss",
    definition: "Disaster scenarios only: time between the first lost write and the disaster.",
    why: "Shows how far behind the archive was; its upper bound is the archiving interval.",
  },
  {
    key: "rpo_lost_count",
    label: "RPO (lost writes)",
    definition: "Number of rows the client was told were successful (acknowledged) but which are not in the table at the end of the experiment.",
    why: "Losing acknowledged data is damage that cannot be undone (payments, orders). The second main metric of the thesis.",
  },
  {
    key: "ambiguous_writes",
    label: "Ambiguous writes",
    definition: "A row that returned an error to the client but is in the table (the connection broke during commit).",
    why: "Not a loss, but if the application retries, it risks writing the same row twice.",
  },
  {
    key: "longest_attempt_s",
    label: "Longest single attempt",
    definition: "The longest time a single write request took (connecting included).",
    why: "Shows whether requests hung. A request to a frozen server can wait until the fault ends if the client has no timeout.",
  },
  {
    key: "split_brain_writes",
    label: "Split-brain writes",
    definition: "Writes the old primary accepted (said 'saved') after the new primary took over, and which were lost in the end.",
    why: "Two servers acting as primary at the same time (split-brain) is the most dangerous kind of fault. This number shows how many transactions were silently lost in that window.",
  },
  {
    key: "lost_before_switch",
    label: "Lost before the switch",
    definition: "Writes the old primary acknowledged before the new primary took over, which were lost because they did not reach the standbys.",
    why: "Shows the price of asynchronous replication: the acknowledgement does not wait for the standby.",
  },
  {
    key: "metrics_max_primaries",
    label: "Most primaries seen in the metrics",
    definition: "The largest number of servers reporting to be primary at the same time according to Prometheus (CNPG metric).",
    why: "Tests whether the monitoring system can see a split-brain. In Example 4 it could not: the old primary could not be scraped in the dangerous window.",
  },
  {
    key: "failed_writes",
    label: "Failed attempts",
    definition: "Number of write attempts that got an error after the fault.",
    why: "A rough indicator of how many user requests would fail.",
  },
];

export const METHOD = {
  title: "Aim and method",
  purpose: {
    heading: "Aim of the experiments",
    paragraphs: [
      "PostgreSQL does not choose a new primary by itself. On Kubernetes an operator (CNPG, Percona) or a human does this. These experiments measure how fast three ways of management recover during faults and maintenance (RTO) and whether they lose acknowledged data (RPO).",
      "An analogy: we build a test track. The cars (CNPG, Percona, manual management) and the obstacles (pod kill, node freeze, network partition, version upgrade, backup, disaster) change; the stopwatch (the measurement engine) always stays the same. That keeps the comparison fair.",
    ],
  },
  setup: {
    heading: "Test setup",
    items: [
      "Local kind cluster: 1 control-plane + 3 worker nodes (Kubernetes v1.37.0).",
      "CloudNativePG v1.30.2 and Percona Operator for PostgreSQL v3.1.1 (Patroni 4.1.5), both with PostgreSQL 18.7: 1 primary + 2 standbys, each on its own node, same resources. Replication is asynchronous by default.",
      "Manual management: the official postgres:18.7 image, a 3-server StatefulSet, a watchdog and a runbook script. Resources and health checks are the same as with the operators.",
      "Backups and the WAL archive go to the RustFS store inside the cluster (S3 compatible). CNPG uses the Barman Cloud Plugin, Percona pgBackRest, manual management pg_basebackup and rclone.",
      "Only one PostgreSQL cluster runs at a time (memory). When the target changes, the other is stopped (CNPG: hibernation, Percona: pause, manual: 0 servers), its data is kept and port 30432 is handed over.",
      "The writer runs on the computer and connects to the cluster through a NodePort. The operator (the script in manual management) always points the Service at the primary.",
      "Prometheus and Grafana run inside the cluster. They are for live monitoring; the numbers in the thesis always come from the result files.",
      "Management components (CNPG operator, Chaos Mesh controller, Prometheus, Grafana) run on the control-plane node, the PostgreSQL servers on the worker nodes. So a node fault does not take the operator with it and mix up two scenarios (since 2026-12-07; in the earlier pod and network experiments the operator's node was not affected).",
    ],
  },
  steps: {
    heading: "Steps of one repetition",
  },
  whyNodePort: {
    heading: "Why not port-forward?",
    text: "kubectl port-forward connects to a single pod and breaks when the primary changes; then we would measure the port-forward, not the failover. Also, the writer, the fault command and the state watcher run in the same Python process, so T0 and T1 are read from the same clock.",
  },
  limits: {
    heading: "Limitations",
    items: [
      "Local kind cluster: the results are meaningful for comparisons under the same conditions, not as absolute values of a real data centre.",
      "Light load: about 20 single-row writes per second. Under heavy load replication lag and RPO may differ.",
      "Measurement resolution: the writer writes every 50 ms. Example 1 showed that during an outage each connection attempt takes ~1 s; the end of an outage can be caught up to ~1 s late.",
      "The state watcher queries the cluster with kubectl every ~0.3 s; because the replicas are also checked at T2, this moment can be caught ~1 s late.",
      "The detection and reaction times in manual management are assumptions: fast team 30 + 30 s, slow team 60 + 240 s. They do not come from a source.",
      "The archiving interval differs between targets (CNPG 300 s, Percona 60 s, manual 60 s). Most of the difference in disaster loss comes from this setting.",
      "The operators are measured with their default settings; with other settings the results change.",
    ],
  },
  findings: {
    heading: "Behaviours verified so far",
    items: [
      {
        title: "Primary lease (hard kill)",
        text: "CNPG uses a Kubernetes Lease object so that there are never two primaries at once. If the old primary crashes before releasing the lease, the candidate cannot become primary until it has seen the lease unchanged for leaseDurationSeconds (default 15 s).",
        source: "cnpgFailover" as const,
      },
      {
        title: "Smart shutdown (graceful delete)",
        text: "When CNPG stops a pod it first does a smart shutdown: it rejects new connections and lets open connections keep working. This lasts up to smartShutdownTimeout (default 180 s); then open connections are cut with a fast shutdown.",
        source: "cnpgInstanceManager" as const,
      },
      {
        title: "Primary isolation (network partition)",
        text: "CNPG considers a primary 'isolated' only if both conditions hold: it cannot reach the Kubernetes API and it cannot reach any other server. Then the liveness probe fails and the container is restarted with a smart shutdown. In Example 4 there was no failover in the peer partition because the API stayed reachable; in the full partition the primary was restarted.",
        source: "cnpgInstanceManager" as const,
      },
      {
        title: "Patroni releases the leader key on shutdown (Percona)",
        text: "According to the Patroni source code, when the leader is shut down and the standbys have received the last checkpoint, it deletes the leader key and lets the standbys race at once. In Example 2 the new primary came after 2.3 s when the pod was deleted; in CNPG the lease was not released in the same delete and 15 s were waited. So deleting a pod is not a real crash for Patroni.",
        source: "patroniHa" as const,
      },
      {
        title: "The write window during a partition",
        text: "The documentation says an isolated primary can accept writes from open sessions during smart shutdown for smartShutdownTimeout (180 s), that this narrows the window but does not close it, and suggests smartShutdownTimeout: 0 if needed. This is exactly what the full partition in Example 4 showed: the old primary accepted writes for ~131 s while the new primary was in service, and 4061 acknowledged writes were lost in total.",
        source: "cnpgFailover" as const,
      },
    ],
  },
};

export const UI = {
  clusterCard: {
    title: "Cluster state",
    primary: "Primary",
    ready: "Ready servers",
    phase: "Phase",
    healthy: "Healthy",
    unhealthy: "Not healthy",
    lease: "Primary lease duration",
    failoverBy: "Failover",
    failoverByHuman: "Human (runbook)",
    patroniTtl: "Patroni leader key (ttl)",
    activeTarget: "Active target",
    smartShutdown: "Smart shutdown timeout",
    unreachable: "Could not reach the cluster or the API.",
    versions: "Versions",
  },
  startForm: {
    title: "New experiment",
    target: "Target (way of management)",
    fault: "Fault type",
    repetitions: "Repetitions",
    repetitionsHelp: "Every repetition starts clean. At least 10 for the thesis; 1-3 are enough for a trial.",
    interval: "Write interval (ms)",
    intervalHelp: "Time between two writes of the writer. A smaller interval means finer measurement.",
    warmup: "Warm-up (s)",
    warmupHelp: "Normal writing time before the fault.",
    warmupMax: "Warm-up upper bound (s)",
    warmupMaxHelp: "Empty: fixed warm-up. Set: in every run the warm-up is picked at random between the two values. 300 and 600 are suggested for the sudden crash, so that the crash falls at different points of the archiving cycle.",
    postFault: "Writes after recovery (s)",
    postFaultHelp: "After the cluster has recovered the writer writes this many seconds more; this shows that the new primary really accepts writes. Then verification runs.",
    rest: "Rest before every repetition (s)",
    restHelp: "Before every repetition (the first included) the cluster waits this long; so every fault hits a cluster that has been healthy for the same time. In the pretest the first run had no rest and CNPG behaved differently.",
    faultDuration: "Fault duration (s)",
    faultDurationHelp: "A network partition or node freeze is removed by itself at the end of this time.",
    replication: "Replication",
    replicationHelp: "Synchronous: a commit does not complete before at least 1 standby confirms (CNPG: dataDurability required; Percona/Patroni: quorum + synchronous_mode_strict). The old setting is restored when the experiment ends.",
    clientTimeout: "Client timeout (s, optional)",
    clientTimeoutHelp: "Empty = the writer waits as long as the driver waits (an application without a timeout). A number = the writer gives up a write after this many seconds and retries with a new connection.",
    replicationKeep: "Cluster setting (currently asynchronous)",
    replicationAsync: "Asynchronous",
    replicationSync1: "Synchronous (1 standby)",
    smartShutdown: "Time to wait for open connections on shutdown — smartShutdownTimeout (s, optional)",
    smartShutdownHelp: "When CNPG stops a PostgreSQL server it first does a \"smart shutdown\": it takes no new connections but waits this many seconds for open connections to finish; when the time is up it stops by cutting the open connections (fast shutdown). Default 180 s. Why it matters: an old primary cut off from the network can keep accepting writes from open connections during this wait; if there is a new primary, these writes are lost (~4200 in the pretest). 0 = stop without waiting. Empty = the cluster's current setting. The old value is restored when the experiment ends.",
    start: "Start experiment",
    starting: "Starting…",
    busy: "An experiment is running right now.",
    campaignRunning: "A campaign is running; no experiment can be started here until it ends. Progress: Overview page.",
    goToActive: "Go to the running experiment",
    notActive: "This target is not active now. Only one PostgreSQL cluster runs at a time (memory); activating it stops the other and keeps its data (~1 min).",
    activate: "Activate this target",
    switching: "Switching target…",
    upgradeNoSettings: "Not used in this operation, because the cluster is rebuilt from the setup file before every run.",
    detection: "Failure detection time (s)",
    detectionHelp: "If the database does not accept writes for this long without a break, the alarm goes off (the watchdog tries once a second). If it comes back by itself earlier, there is no alarm.",
    reaction: "Time to start the intervention (s)",
    reactionHelp: "Time from the alarm until the on-call person starts working. Before starting, they try one more write; if it works, they leave things alone.",
    teamProfiles: "Presets",
    teamFast: "Fast team (30 + 30 s)",
    teamSlow: "Slow team (60 + 240 s)",
    plannedNoHuman: "A human starts this operation anyway: no detection or reaction time applies, the script starts at T0.",
    datasetMb: "Data to load (MB)",
    datasetMbHelp: "Random data loaded at reset. Sets the size of the backup and the restore.",
    pitrAfter: "Writes after the target (s)",
    pitrAfterHelp: "How long the writer keeps writing after the PITR target time. These writes must not come back in the restore.",
    notForPercona: "Percona already does this by default",
    cnpgOnly: "This is a CNPG-specific setting (smartShutdownTimeout in the Cluster object). In Percona, Patroni stops PostgreSQL; this panel does not change Patroni's shutdown behaviour, so the field is disabled.",
    estimate: "Estimated time",
  },
  experiment: {
    stages: "Stages",
    run: "Run",
    liveChart: "Writer: successful and failed writes per 0.25 s",
    liveChartHelp: "Horizontal axis: seconds relative to the fault (T0 = 0). The red area is the time the writer could not write to the database.",
    success: "successful",
    failure: "failed",
    timeline: "Cluster event timeline",
    results: "Results",
    medians: "Median (min – max)",
    resetNow: "Now",
    operationValues: "Additional measurements (warm-up, replicas, backup, restore, PITR, on-call)",
    interpretation: "Automatic first interpretation",
    interpretationHelp: "Rule-based and built only on verified operator behaviour. If no rule matches, no explanation is invented.",
    noInterpretation: "No automatic explanation.",
    comment: "My notes",
    commentPlaceholder: "Your observations and questions about this experiment, how you will use it in the thesis…",
    save: "Save",
    saved: "Saved",
    grafana: "Grafana panels",
    grafanaHelp: "Live metrics from Prometheus. Grafana only shows data from the time the cluster was up; the thesis numbers come from the result files.",
    openGrafana: "Open in Grafana",
    cancel: "Stop experiment",
    download: "Download",
    config: "Experiment settings",
    waiting: "Waiting for data…",
    source: "source",
    migrated: "This experiment was migrated from older (Turkish-named) results; it has no live event log.",
    noGrafanaData: "No time range is recorded for this experiment. Grafana data cannot be shown; the results are in the table below.",
  },
  list: {
    title: "Experiments",
    empty: "No experiments yet.",
    started: "Started",
    target: "Target",
    fault: "Fault",
    runs: "Runs",
    status: "Status",
    rto: "Median RTO",
    outage: "Median outage",
    lost: "Lost writes",
  },
};

// ---------------------------------------------------------------- guide page
export const PROGRESS: Record<Progress, { label: string; icon: string; color: string }> = {
  done: { label: "Done", icon: "✓", color: "var(--good)" },
  partial: { label: "Partly", icon: "◐", color: "var(--warning)" },
  next: { label: "Next", icon: "→", color: "var(--accent)" },
  todo: { label: "Not done", icon: "○", color: "var(--ink-2)" },
};

export const GUIDE = {
  title: "Guide and status",
  intro:
    "The system is made of layers on top of each other; every layer needs the one below. Docker is the ground floor, kind the building, PostgreSQL the kitchen inside, the operator (or the on-call person in manual management) the manager, the API the referee running the experiment, the panel the referee's remote control, and Grafana the screen on the wall.",
  liveTitle: "What is running right now?",
  liveHelp: "Checked through the API every 5 seconds. If the API is down, this box cannot update either.",
  apiDown: "Could not reach the API. Start the API and the panel with deploy\\start.ps1.",
  apiOutdated: "The API is running but with old code (it does not know this check). Press Ctrl+C in the API window and start it again.",
  components: {
    api: { label: "API (FastAPI, :8000)", layer: 4 },
    kind: { label: "kind cluster (4 nodes)", layer: 1 },
    operator: { label: "Manager (operator of the active target)", layer: 2 },
    postgres: { label: "PostgreSQL cluster (1 primary + 2 standbys)", layer: 2 },
    prometheus: { label: "Prometheus (:19090)", layer: 3 },
    prometheus_api_scrape: { label: "Prometheus → API metrics", layer: 3 },
    grafana: { label: "Grafana (:13000)", layer: 3 },
    chaos_mesh: { label: "Chaos Mesh (fault tool)", layer: 3 },
  } as Record<string, { label: string; layer: number }>,
  layers: [
    { n: 5, name: "Panel (Next.js)", role: "The screen you see", by: "start.ps1" },
    { n: 4, name: "API (FastAPI) + experiment engine", role: "Does the measurement when you press the button", by: "start.ps1" },
    { n: 3, name: "Prometheus + Grafana, Chaos Mesh", role: "Live charts and the fault tool (inside the cluster)", by: "setup.ps1" },
    { n: 2, name: "PostgreSQL (3 servers) + manager", role: "The thing we measure", by: "setup.ps1" },
    { n: 1, name: "kind cluster (4 nodes)", role: "A small Kubernetes on the computer", by: "setup.ps1" },
    { n: 0, name: "Docker Desktop", role: "The ground for everything", by: "You start it" },
  ],
  scripts: [
    {
      name: "deploy\\setup.ps1",
      when: "At the first setup or if the cluster was deleted. Not run every day; running it again does no harm (it skips what exists).",
      steps: [
        ["kind cluster pgrel: 1 control-plane + 3 worker nodes", "Every PostgreSQL server on its own machine, so that the others stay up when one crashes."],
        ["CNPG and Percona operators", "The 'managers' that do the failover. In manual management the runbook script does this job."],
        ["PostgreSQL cluster: 1 primary + 2 standbys", "The thing we measure. Reachable from the computer at 127.0.0.1:15432."],
        ["Prometheus + Grafana", "For the live charts."],
        ["cert-manager, RustFS and Barman Cloud Plugin (deploy\\backup\\setup-backup.ps1)", "The store for backups and the WAL archive, and its certificates."],
        ["Chaos Mesh v2.8.9 (with Helm; deploy\\chaos-mesh\\values.yaml)", "Injects faults such as pod kill and network partition. kind uses containerd, so it is installed with the containerd setting; a single controller for memory, dashboard off."],
        ["Waits until the cluster is ready", "An experiment started before that would give meaningless results."],
        ["Python environment (.venv) and packages", "The measurement engine and the API run with these."],
        ["Panel packages (npm install)", "For Next.js to run."],
      ],
    },
    {
      name: "deploy\\start.ps1",
      when: "Every time you want to use the panel. Opens two new windows; press Ctrl+C in them to stop. The cluster keeps running.",
      steps: [
        ["API: uvicorn pgrel.api.main:app --host 0.0.0.0 --port 8000", "Runs the experiment: writer, fault, measurement, results/ files and the live event stream. Listens on 0.0.0.0 because Prometheus in the cluster scrapes the metrics from host.docker.internal:8000."],
        ["Panel: npx next dev --hostname 127.0.0.1 --port 3000", "Buttons, live chart, results and notes: http://127.0.0.1:3000"],
      ],
    },
    {
      name: "deploy\\teardown.ps1",
      when: "To free all memory or to rebuild from scratch.",
      steps: [["Deletes the cluster together with the PostgreSQL data", "Does not touch the results/ folder. To set up again: setup.ps1."]],
    },
    {
      name: "deploy\\rebuild-replica.ps1",
      when: "If PostgreSQL shows 'Down' in the guide and a CNPG standby keeps restarting (e.g. 'requested timeline N is not a child of this server's history'). CNPG only.",
      steps: [
        ["powershell -File deploy\\rebuild-replica.ps1", "Lists the servers and the primary; deletes nothing."],
        ["powershell -File deploy\\rebuild-replica.ps1 -Instance pg-exp-3", "Asks for confirmation; deletes that standby's disk (PVC) and pod. The operator copies it again from the primary; the script waits until 3/3 are ready. It does not touch the primary (it refuses)."],
      ],
    },
    {
      name: "python -m pgrel.cli (from the backend folder)",
      when: "Experiment without the panel: when the panel is closed or memory is short.",
      steps: [["..\\.venv\\Scripts\\python -m pgrel.cli --fault primary-pod-kill --repetitions 3 --group trial", "Runs the same experiment engine and writes the results under results/trial/."]],
    },
    {
      name: "python -m pgrel.campaign campaign-02 (from the backend folder)",
      when: "The main campaign: all scenarios × 10 runs. If interrupted, the same command continues from the run where it stopped.",
      steps: [
        ["--dry-run", "Starts nothing; prints the remaining scenarios and the estimated time."],
        ["While the campaign runs", "No experiment can be started and the target cannot be changed from the panel; progress shows on the Overview page."],
        ["docs/campaign-02.md", "Report refreshed after every scenario."],
      ],
    },
  ],
  impact: {
    title: "What happens if one of them is down?",
    rows: [
      ["Docker Desktop", "Nothing works.", "no"],
      ["kind cluster / PostgreSQL", "The panel says 'Could not reach the cluster', the button is disabled.", "no"],
      ["API", "The panel gets no data and cannot start experiments.", "cli"],
      ["Panel", "No screen.", "cli"],
      ["Prometheus / Grafana", "The embedded charts stay empty.", "yes"],
      ["Chaos Mesh", "Chaos Mesh faults cannot start; pod delete with kubectl works.", "yes"],
    ] as [string, string, "yes" | "no" | "cli"][],
    note: "Critical chain: Docker → kind → manager → PostgreSQL → experiment engine. Grafana is not in this chain, it is only a display. The thesis numbers always come from the files the engine writes.",
  },
  daily: {
    title: "Daily use",
    steps: [
      "Start Docker Desktop and wait until it is fully up.",
      "Check the cluster: kubectl get nodes → 4 nodes must be 'Ready'. If not: deploy\\teardown.ps1, then deploy\\setup.ps1.",
      "powershell -File deploy\\start.ps1 → open http://127.0.0.1:3000 in the browser",
      "If PostgreSQL shows 'Down' in the guide: kubectl -n cnpg-exp get pods → if a standby keeps restarting, deploy\\rebuild-replica.ps1.",
      "When you are done, close the two windows (memory). If you will not work for a long time, deploy\\teardown.ps1.",
    ],
  },
  roadmapTitle: "Development stages",
  roadmapHelp: "Every example builds on the previous one. Details: docs/IMPLEMENTATION-PLAN.md",
  roadmap: [
    { n: "1", title: "CNPG + primary pod kill", detail: "kind, CNPG, writer, verifier, experiment engine. 3 hard + 3 graceful runs; lease and smart shutdown findings.", status: "done" },
    { n: "Panel", title: "Experiment panel", detail: "Next.js + FastAPI + Prometheus/Grafana; live tracking, results, automatic interpretation, notes. Names in English.", status: "done" },
    { n: "4", title: "Faults with Chaos Mesh + node fault", detail: "Pod kill and network partition (Chaos Mesh), node freeze (Docker) from the panel. Works on all three targets.", status: "done" },
    { n: "2", title: "Percona Operator for PostgreSQL", detail: "v3.1.1 (Patroni). Failover, synchronous replication, upgrade, backup, disaster and PITR.", status: "done" },
    { n: "3", title: "Manual management", detail: "StatefulSet + watchdog + runbook. Detection and reaction times are set from the panel; all operations work.", status: "done" },
    { n: "5", title: "Backup and restore", detail: "RustFS store; backup under load, disaster (forced delete and sudden crash), PITR. Tried on all three targets.", status: "done" },
    { n: "6", title: "Minor version upgrade (rolling update)", detail: "18.6 → 18.7; in place and with a switchover first. Tried on all three targets.", status: "done" },
    { n: "7", title: "Batch runs and statistics", detail: "Campaign tool, resume where it stopped, three-target report, statistics. campaign-01 counted as a pretest (docs/campaign-01.md).", status: "done" },
    { n: "8", title: "Main campaign (campaign-02)", detail: "40 scenarios × 10 runs (2026-12-20 → 2026-12-21) → the result tables of the thesis. Data audit: docs/campaign-02-audit.md.", status: "done" },
    { n: "9", title: "Comparison page", detail: "The results of the three targets side by side for every scenario, with charts (Comparison page).", status: "done" },
  ] as { n: string; title: string; detail: string; status: Progress }[],
  formsTitle: "Comparison with the forms (YÖK and SABİS, 2026-12-07)",
  formsHelp: "The forms describe the whole thesis as 'to do'; nothing contradicts them. The table shows which part is already done.",
  forms: [
    { item: "Thesis language Turkish; CNPG; kind; 1 primary + 2 standbys", status: "done", note: "Exactly the same" },
    { item: "Python client, every write with a unique id; lost acknowledged transactions = RPO; fault to first successful write = RTO", status: "done", note: "Measured with these definitions" },
    { item: "Grafana-based panel", status: "done", note: "Grafana panels are embedded in the page" },
    { item: "Number of failed requests", status: "done", note: "Measured" },
    { item: "Internal architecture analysis, flow diagrams", status: "partial", note: "General architecture diagram and lease / leader key findings exist; no detailed flow diagrams" },
    { item: "Latency values", status: "done", note: "Every write's duration is recorded; p50, p99 and maximum in the backup scenario" },
    { item: "Faults with Chaos Mesh: pod kill, node shutdown, network partition", status: "done", note: "Pod kill and network partition with Chaos Mesh; node fault with Docker (not in Chaos Mesh's Kubernetes mode). 10 runs each in the pretest (campaign-01)" },
    { item: "Percona Operator for PostgreSQL", status: "done", note: "Every scenario with 10 runs in campaign-02" },
    { item: "Comparison with manual management without an operator", status: "done", note: "Every scenario with 10 runs in campaign-02" },
    { item: "Backup and restore; minor version upgrade", status: "done", note: "10 runs each on all three targets in campaign-02" },
    { item: "Fault injection with Chaos Mesh from a user panel (advisor's request)", status: "done", note: "Chaos Mesh faults can be chosen in the panel" },
    { item: "At least 10 repetitions per scenario", status: "done", note: "campaign-02: 40 scenarios × 10 runs" },
    { item: "Mean, median, standard deviation, confidence interval", status: "done", note: "Mean ± sd, 95% confidence interval (Student t), median, min–max" },
  ] as { item: string; status: Progress; note: string }[],
};

export const COMPARE = {
  title: "Comparison",
  intro: "The approaches side by side in every scenario group of a campaign: same fault, same measurement, same number of runs. The table gives the mean, the 95% confidence interval, the median and min–max; the dot plot shows every run on its own; the write chart puts the chosen run on one time axis.",
  campaign: "Campaign",
  group: "Scenario group",
  pretest: "pretest: CNPG and Percona only, no replica check at T2",
  what: "What is done?",
  why: "Why?",
  table: "Metrics",
  tableHelp: "Cell: mean ± standard deviation, below it [95% confidence interval] · median · min–max. Hover over a metric name to see its meaning.",
  dots: "Run by run",
  dotsHelp: "Every dot is a run, the vertical line is the median. Hover over a dot to see the run number and value; click it to open that run's write chart.",
  metric: "Metric",
  noValue: "no value",
  writes: "Write chart, overlaid",
  writesHelp: "Successful writes per second of every approach in the chosen run. Where the line drops to zero, the application cannot write. T0 = moment of the fault or operation.",
  run: "Run",
  perSecond: "successful writes / s",
  loading: "Loading…",
  openExperiment: "experiment page",
  logScale: "log scale",
  linScale: "linear scale",
  aim: "Aim:",
  look: "What to look at?",
  tableAim: "To see which approach is better on average, and whether the difference is real or just run-to-run variation.",
  tableLook: [
    "If the confidence intervals of two approaches do not overlap, the difference is not a coincidence.",
    "If the mean and the median are far apart, a few extreme runs pull the mean; then trust the median.",
    "\"no value\" means the metric never occurred in this scenario (for example, the primary never changed).",
  ],
  dotsAim: "To show what the mean hides: is the result the same in every run, or does the system sometimes behave differently?",
  dotsLook: [
    "If the dots form a tight cluster, the behaviour is consistent.",
    "If there are two separate clusters, the system recovers in two different ways (for example Percona pod kill at about 3 s and 5 s).",
    "Click a dot that stands far away; the write chart below shows what happened in that run.",
  ],
  writesAim: "To see the event behind the numbers: when the outage started, how long it lasted, how the application recovered.",
  writesLook: [
    "The width of the part where the line stays at zero is the time the application could not write.",
    "If the line never drops after T0, the user saw no outage.",
    "If the line stays below its old level after recovery, the system is not yet at full strength.",
  ],
};

// Smaller texts of pages and components.
export const TEXT = {
  loading: "Loading…",
  sources: "Sources",
  checked: "checked",
  home: {
    title: "Experiment control panel",
    overviewLink: "Overview and concepts →",
    methodLink: "Aim, method and measured values →",
  },
  method: {
    faultTypes: "Fault types",
    chaosGrace: "Chaos Mesh's pod-kill also uses a grace period (gracePeriod) of 0 by default;",
    metricsHeading: "Measured values and why we measure them",
  },
  guide: {
    layers: "Layers",
    scriptsTitle: "Start commands: which one starts what, and why?",
    whatStarts: "What it starts / installs",
    whyMatters: "Why it matters",
    down: "When down",
    effect: "What happens",
    canMeasure: "Can we still measure?",
    impact: { yes: "✓ Yes, not affected", cli: "✓ From the command line", no: "✕ No" },
    example: "Example",
    content: "Content",
    status: "Status",
    formItem: "What the form says",
    note: "Note",
  },
  components: {
    up: "✓ Running",
    down: "✕ Down",
    layer: "Layer",
    answering: "Answering",
    othersUnknown: "The other layers are checked through the API, so their state is unknown right now.",
    lastCheck: "Last check",
  },
  architecture: {
    cluster: "Kubernetes cluster",
    writes: "writes",
    archive: "backup + WAL archive",
    watches: "watches, chooses the new primary",
    injects: "injects faults",
    writer: "Writer",
    writerSub: "measures the outage",
    engine: "Experiment engine",
    serviceSub: "fixed address",
    store: "RustFS store",
    storeSub: "backups",
    manager: "Manager: one per experiment",
    operator: "operator",
    manual: "Manual",
    manualSub: "human + script",
  },
  catalogue: {
    fault: (s: number) => `fault ${s} s`,
    sync: "synchronous",
    async: "asynchronous",
    team: (d: number, r: number | undefined) => `detection ${d} s + reaction ${r} s`,
    warmupRange: (a: number | undefined, b: number) => `writes before ${a}–${b} s, random`,
    warmup: (a: number) => `writes before ${a} s`,
    data: (mb: number) => `${mb} MB data`,
    client: (s: number) => `client waits ${s} s`,
    defaults: "default settings",
    summary: (scenarios: number, runs: number) => `${scenarios} scenarios × ${runs} runs`,
    hours: (h: number) => `~${h} hours`,
    runsDone: "runs done",
    errors: (n: number) => `${n} errors`,
  },
  experiment: {
    notSelected: "No experiment selected.",
    backToList: "Back to the experiment list",
    whatTitle: "What does this experiment do?",
    writerEvery: (ms: number) => `The writer writes a single numbered row every ${ms} ms.`,
    warmupRandom: (a: number, b: number) => `${a}–${b} s (picked at random)`,
    afterWarmup: (w: string) => `After a warm-up of ${w}, the fault is injected (T0).`,
    untilHealthy: (s: number) => `Every change is recorded until the cluster is healthy again, then the writer writes ${s} s more and every acknowledged write is checked in the table.`,
    versions: "Versions",
    before: "before",
    ready: "ready",
    oldNew: "Old → new primary",
    yes: "yes",
    no: "no",
    saveFailed: "could not save",
    lastSaved: "last saved",
    why: "Why do we measure it?",
    outage: "outage",
    t0: "T0 fault",
    longestAttempt: "longest attempt",
    minutes: "min",
  },
  setup: {
    caption: "Everything runs on one computer: the experiment engine on the computer, PostgreSQL and the management components in the kind cluster inside Docker. The management components sit on the control-plane node, the PostgreSQL servers on separate worker nodes, so a node fault does not take the operator with it.",
    host: "Computer (Docker Desktop)",
    browser: "Browser",
    browserSub: "panel + embedded Grafana",
    panel: "Panel",
    engine: "Experiment engine",
    engineSub1: "writer · fault · observer",
    engineSub2: "verifier (Python)",
    cluster: "kind cluster (Kubernetes 1.37.0)",
    controlPlane: "control-plane node",
    operator: "Operator",
    chaosSub: "fault tool",
    storeSub: "backup store",
    workers: "worker nodes",
    node: (n: number) => `worker node ${n}`,
    writes: "writes",
    manages: "manages",
    archive: "backup + WAL archive",
    fault1: "red arrow: injects faults",
    fault2: "(Chaos Mesh, docker pause)",
  },
  compare: {
    runs: "runs",
    median: "median",
  },
  resultColumns: {
    first_error_s: "First error",
    rto_write_s: "RTO (write)",
    outage_window_s: "Outage window",
    max_commit_gap_s: "Longest commit gap",
    longest_attempt_s: "Longest single attempt",
    target_selected_s: "Candidate chosen",
    primary_switched_s: "Primary changed",
    healthy_reported_s: "Looked healthy",
    full_recovery_s: "Full recovery",
    confirmed_writes: "Acknowledged",
    failed_writes: "Failed",
    rpo_lost_count: "RPO lost",
    split_brain_writes: "Split-brain writes",
    ambiguous_writes: "Ambiguous",
  } as Record<string, string>,
  operationColumns: {
    warmup_s: "Writes before the fault",
    replica_stuck: "Replica left behind",
    detection_s: "Detection time (setting)",
    reaction_s: "Reaction time (setting)",
    outage_detected_s: "Alarm time (from T0)",
    runbook_action: "What the on-call person did",
    runbook_script_s: "Script duration (until promote)",
    backup_duration_s: "Backup duration",
    backup_size_bytes: "Backup size",
    backup_instance: "Server that took the backup",
    latency_before_p99_ms: "Latency p99 (before)",
    latency_during_p99_ms: "Latency p99 (during backup)",
    latency_during_max_ms: "Longest latency (during backup)",
    lost_before_crash_s: "Time span of the loss",
    delete_duration_s: "Deletion time",
    restore_duration_s: "Restore time",
    probe_table_restored: "Measurement table restored",
    pitr_target_time: "PITR target",
    pitr_missing_before_target: "Before target, missing",
    pitr_present_after_target: "After target, present",
  } as Record<string, string>,
  medianTiles: {
    rto_write_s: "RTO (write)",
    max_commit_gap_s: "Longest commit gap",
    full_recovery_s: "Full recovery (T2)",
    rpo_lost_count: "RPO lost writes",
  } as Record<string, string>,
  runbookActions: {
    "no-alarm": "no alarm",
    "recovered-before-action": "no intervention needed",
    failover: "failover",
  } as Record<string, string>,
  grafanaPanels: {
    1: "Writer: successful / failed writes",
    3: "PostgreSQL role",
    4: "Replication lag",
    5: "Experiment stage",
  } as Record<number, string>,
};

// Texts of the overview page. Scenario texts come from the API (backend/pgrel/i18n.py).
export const OVERVIEW = {
  title: "Overview",
  question: "How reliable is it to leave PostgreSQL on Kubernetes to an operator, compared with managing it by hand?",
  intro:
    "We apply the same faults and the same maintenance tasks to three ways of management. Each time we look at two things: how long could the application not write, and was data that was reported as 'saved' lost?",

  architecture: {
    heading: "Parts of the system",
    caption:
      "The layout is the same for all three targets: one primary, two standbys, one fixed address, one backup store. The only thing that changes is who manages them.",
    parts: [
      { name: "Writer", text: "A small program running on the computer. Writes about 20 numbered rows per second and notes which ones were acknowledged." },
      { name: "Service", text: "The address that does not change. The application connects to the same address even when the primary changes." },
      { name: "Primary and standby", text: "Only the primary accepts writes. The standbys receive its WAL and apply the same changes." },
      { name: "Manager", text: "Watches the primary and, when it fails, picks the standby that takes over: CNPG, Percona or a human." },
      { name: "RustFS store", text: "Where the backups and the WAL archive are kept. It stays even if the whole cluster is deleted." },
      { name: "Experiment engine", text: "Injects the fault, records what happens with its time and finally checks the table for loss. Uses Chaos Mesh for network partitions." },
    ],
  },

  managers: {
    heading: "Who manages, and how?",
    rows: [
      ["What?", "Kubernetes operator", "Kubernetes operator", "No operator; StatefulSet and scripts"],
      ["Who notices the fault", "The central operator", "Patroni on every server", "Watchdog and alarm"],
      ["Who chooses the new primary", "The operator", "The Patronis, among themselves", "On-call human, with a script"],
      ["To avoid two primaries at once", "Primary lease (Lease)", "Leader key with a ttl (30 s)", "The Service is moved to the new server first"],
      ["WAL archiving interval", "300 s (default)", "60 s (default)", "60 s (our choice)"],
      ["Analogy", "A manager running things from the centre", "A team that elects its own chief", "An on-call person woken by a phone call"],
    ],
    note:
      "An operator is an expert program added to Kubernetes. If Kubernetes is the building manager, the operator is the database expert on call 24/7. In manual management Kubernetes still brings a crashed pod back by itself; a human is needed only when that is not enough.",
  },

  steps: {
    heading: "How does an experiment proceed?",
    items: [
      ["Preparation", "Checks that the cluster is healthy and every replica follows the primary. For operations the cluster is rebuilt from scratch."],
      ["Warm-up", "The writer writes normally for a while."],
      ["T0", "The fault is injected or the operation is started. All durations are measured from this moment."],
      ["Recovery", "The way of management does its job. The moment writes come back (T1) and the moment the cluster is fully ready (T2) are recorded."],
      ["Verification", "Every acknowledged number is looked up in the table. A missing number is lost data."],
    ],
  },

  freeze: {
    heading: "Example: where does the time go when a machine freezes?",
    help: "10-minute node freeze, 2026-12-19, 1 run each. A preliminary result; the thesis uses the campaign's numbers.",
    decide: "noticing and deciding",
    act: "switch",
    rows: [
      { label: "Percona", decide: 24.6, total: 26.2 },
      { label: "Manual, fast team", decide: 60.3, total: 63.5 },
      { label: "CNPG", decide: 49.9, total: 71.7 },
      { label: "Manual, slow team", decide: 301.4, total: 304.3 },
    ],
    note:
      "A frozen machine gives no error, it just goes silent. So most of the time goes not into the switch but into the decision 'it is really broken'. The waiting times in manual management (30 + 30 s and 60 + 240 s) are our assumptions.",
  },

  catalogue: {
    heading: "Scenarios in the campaign",
    help: "The thesis numbers come from here. Every row repeats the same fault or operation on all targets.",
    what: "What is done?",
    why: "Why?",
    total: "Estimated total",
    running: "The campaign is running now",
    notStarted: "The campaign has not started yet.",
    failed: "Could not read the scenarios. The API may be running old code or be down.",
    status: { waiting: "waiting", running: "running", done: "done", failed: "error" } as Record<string, string>,
  },

  concepts: {
    heading: "Concept library",
    groups: [
      {
        title: "Kubernetes",
        items: [
          ["Kubernetes", "A system that manages many computers as one pool. You write what you want, and it keeps bringing the state in line with it."],
          ["Node", "A computer in the cluster. Here it is simulated inside Docker (kind)."],
          ["Pod", "A box with a running program. Every PostgreSQL server is a pod."],
          ["StatefulSet", "A setup that gives pods a fixed name and a fixed disk. We use it in manual management."],
          ["Operator", "An add-on program that teaches Kubernetes how to manage a certain application."],
          ["Chaos Mesh", "A tool that causes faults on purpose: like a fire drill. It only injects the fault; we do the measuring."],
        ],
      },
      {
        title: "PostgreSQL",
        items: [
          ["Primary / standby", "The main server that accepts writes / the copy that follows it."],
          ["WAL", "The log every change is written to first. Replicas and backups stay current with it."],
          ["Asynchronous replication", "The primary says 'saved' without waiting for the replica. Fast; the last writes may be lost in a failover."],
          ["Synchronous replication", "The primary does not say 'saved' before at least one replica says 'got it'. If the replicas cannot be reached, writes wait."],
          ["Timeline", "Every failover starts a new history. A server left on the old history cannot follow the new primary."],
          ["Checkpoint", "Writing the changes in memory to disk. A backup starts with it, and most of its time goes into waiting for it."],
        ],
      },
      {
        title: "Faults and recovery",
        items: [
          ["Failover", "A standby taking over when the primary fails."],
          ["Switchover", "The planned version of the same switch; used for maintenance and version upgrades."],
          ["Split-brain", "Two primaries accepting writes at the same time. In the end what one of them wrote is thrown away."],
          ["RTO", "How long could we not write?"],
          ["RPO", "How much acknowledged data was lost?"],
          ["PITR", "Going back in time by restoring a backup and applying the WAL up to a chosen moment."],
        ],
      },
    ],
  },

  confusions: {
    heading: "Common confusions",
    items: [
      ["Is the fastest failover the best?", "No. A very impatient system also fails over on a hiccup that would pass by itself: needless downtime and a risk of data loss. There is a balance between noticing a fault early and false alarms."],
      ["Is data safe once it is written to the WAL?", "On a single server, yes. In a failover only if that WAL also reached the server that becomes the new primary. That is why the old primary's writes are lost in a network partition."],
      ["Do we need backups when we have replicas?", "Yes. A wrong DELETE reaches every replica within seconds. Replicas protect against server failure; backups and the WAL archive protect against human error and large-scale disaster."],
      ["Is a cluster that shows 3/3 ready sound?", "Not always. In CNPG we saw a replica not following the new primary after a node freeze (7 and 19 December 2026). That is why every run now checks all replicas separately."],
      ["Does CNPG losing more in a crash mean it is worse?", "Not directly; the archiving interval sets the loss. We measure CNPG with its default 300 s and manual management with our choice of 60 s. This is a difference in settings."],
    ],
  },
};
