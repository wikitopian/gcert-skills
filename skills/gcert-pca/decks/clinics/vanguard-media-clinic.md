## Case-Study Clinic: Vanguard Stream Media — Split-Screen Reference Dossier

> [!IMPORTANT]
> **Split-Screen Exam Mode**: Keep this enterprise dossier in mind (or expanded in your deck viewer) while answering Cards 2–8. Every distractor violates at least one explicit or implicit constraint below.

### Company Background
**Vanguard Stream Media** operates a global SVOD/AVOD streaming platform serving **18 million monthly active viewers across 65 countries** with a **4.2 PB media catalog** growing by `180 TB/month`. Studio partners and creators upload `20–150 GB` 4K/HDR ProRes and mezzanine master files. Thursday–Saturday premiere drops trigger an **8x surge in 4K transcode demand** (creating **72-hour publishing queues**) and a **12x spike in concurrent viewer traffic**. In addition, Vanguard must evacuate **3.5 PB of archival film masters** from an expiring Burbank LTO tape vault within **60 days** and satisfy major Hollywood studio DRM audits.

### Existing Technical Environment
- **Ingest & Burbank Tape Vault**: Creators upload `20–150 GB` masters over single-stream HTTPS `POST` through 12 Los Angeles NGINX web VMs (socket drops force full restarts). The **3.5 PB** Burbank LTO-7 tape archive shares a **1 Gbps** corporate ISP link (`70%` utilized during business hours).
- **Transcode Farm**: 96 bare-metal NVIDIA GPU servers in Los Angeles running `18%` utilized Mon–Wed and `100%` saturated Thu–Sat (`72-hour` backlog) generating HLS/DASH ABR ladders and custom AV1/HDR profiles.
- **DRM & Edge CDN**: Widevine/FairPlay/PlayReady DRM keys reside in base64-encoded Kubernetes `Secret` / `ConfigMap` manifests; a regional third-party web CDN achieves only a **54% cache-hit ratio** and uses static URLs vulnerable to pirate hotlinking.
- **Cataloging & Telemetry**: Human editors manually write chapter markers and subtitles (`4-day` turnaround); catalog search uses MySQL `LIKE '%query%'`; playback QoE heartbeats write directly to a single PostgreSQL reporting VM.

### Business & Technical Requirements
1. **60-Day 3.5 PB Tape Exit**: Migrate `3.5 PB` from Burbank to Google Cloud within 60 days without saturating the 1 Gbps corporate WAN link, and enable resilient direct creator uploads for `150 GB` files.
2. **Elastic Cost-Capped Transcoding**: Eliminate 72-hour weekend transcode queues while avoiding paying 24/7 for idle Monday–Wednesday GPU hardware.
3. **Zero-Penalty Mezzanine Storage Tiering**: Automatically tier `4.2 PB+` of rarely touched mezzanine masters to low-cost archival storage **without incurring retrieval fees or early-deletion penalties** when editorial teams unpredictably pull vintage titles for remastering.
4. **Studio DRM & Anti-Piracy Edge**: Enforce **FIPS 140-3 Level 3** hardware-backed DRM master key custody, eliminate plaintext Kubernetes secrets, maximize global 4K video cache offload, and require cryptographic edge token validation on streaming segments.
5. **Multimodal Localization & Real-Time QoE**: Automate 28-language subtitling, scene chaptering, and semantic video search while ingesting high-velocity playback QoE beacons from 18M viewers without database locking.

### Executive Statements
- **Julianne Sato (Chief Content & Revenue Officer)**: *"Missing a Friday premiere because of a 72-hour transcode queue breaches studio contracts, and tier-1 studios demand FIPS 140-3 Level 3 HSM custody for DRM root keys plus tokenized edge anti-piracy. We also need instant 28-language subtitles and semantic scene discovery."*
- **Devon Brooks (CTO)**: *"Raw 150 GB creator uploads must never proxy through our application web servers. Give me direct resumable object ingest, decoupled event-driven GPU transcoding that bursts onto cheap Spot capacity, and a video-native global CDN."*
- **Clara Lindqvist (VP of FinOps & Media Operations)**: *"We have 60 days to move 3.5 petabytes off Burbank tape behind a 1 Gbps ISP circuit. Once in the cloud, 90% of mezzanine masters go cold, but unpredictable director's-cut remasters mean I refuse to pay Archive retrieval fees or 365-day early-deletion surcharges."*

### Target Reference Topology

![Vanguard Stream Media Target Architecture](skill://gcert-pca/images/case-global-media-genai.webp)

---

### Question 1 — Creator 150 GB Resumable Ingest & 3.5 PB Burbank Vault Evacuation (Choose two)

Vanguard must simultaneously fix dropped `150 GB` creator uploads that currently overwhelm Los Angeles NGINX VMs and migrate the **3.5 PB** Burbank LTO tape archive within **60 days** without saturating Burbank's **1 Gbps** corporate WAN (`70%` utilized). Which **two** ingestion architectures should you combine? *(Choose two.)*

- [x] Issue short-lived Cloud Storage V4 Signed URLs from the creator portal API so creator clients perform multipart resumable uploads directly to Cloud Storage buckets.
  > Correct: V4 Signed URLs combined with Cloud Storage resumable upload sessions let creators upload 150 GB ProRes files directly to Google edge endpoints—bypassing web tier proxies completely and resuming seamlessly from the last committed byte chunk on Wi-Fi drops.
- [x] Stage the extracted Burbank LTO tape masters onto encrypted Google Cloud Transfer Appliance units and ship them physically to Google Cloud for ingestion.
  > Correct: Over the 300 Mbps of spare WAN capacity on Burbank's 1 Gbps circuit, uploading 3.5 PB online would take well over 1,000 days (and >324 days even at 100% 1 Gbps saturation); Transfer Appliance is mandatory to meet the 60-day evacuation deadline without starving corporate WAN traffic.
- [ ] Deploy Storage Transfer Service on-premises agents across 12 Burbank VMs configured with a 900 Mbps bandwidth cap to upload the 3.5 PB archive over the existing 1 Gbps ISP link.
  > Fails two constraints: A 900 Mbps cap saturates the 70%-utilized corporate WAN link during business hours and still requires ~360+ days of continuous transfer—missing the hard 60-day vault exit deadline by 10 months.
- [ ] Replace the Los Angeles NGINX VMs with a Cloud Run service behind a Global External Application Load Balancer to receive 150 GB single-stream HTTPS `POST` uploads and stream them to Cloud Storage.
  > Fails constraints: Proxying 150 GB files through Cloud Run violates Devon Brooks's requirement that uploads never traverse application servers, hits Cloud Run HTTP/1 request payload and request timeout limits, and wastes compute billing on byte forwarding.
- [ ] Provision a 10 Gbps Dedicated Interconnect circuit to the Burbank tape vault immediately and run `gsutil cp` single-threaded scripts from the tape server.
  > Fails practical migration constraints: Ordering, cross-connecting, and turning up new Dedicated Interconnect fiber circuits for a closing 60-day archive vault wastes telco lead time and CapEx when physical Transfer Appliances solve one-time multi-petabyte evacuation deterministically.

---

### Question 2 — Eliminating 72-Hour Weekend Transcode Backlogs Cost-Effectively

Vanguard's transcode workload jumps **8x** every Thursday–Saturday (`72-hour` backlog today) and drops to `18%` baseline Monday–Wednesday. Standard creator uploads require conventional HLS/DASH ABR ladders, while flagship studio titles require custom containerized AV1/HDR encoding shaders on NVIDIA GPUs. How should you architect the transcode tier to eliminate premiere queues while minimizing idle compute spend?

- [x] Configure Cloud Storage `OBJECT_FINALIZE` notifications to publish to Pub/Sub via Eventarc, routing standard creator uploads to the managed Transcoder API and queuing custom AV1/HDR studio jobs in Google Cloud Batch running on Spot GPU VMs with frame-segment checkpointing.
  > Correct: Pub/Sub decouples upload bursts from worker capacity; Transcoder API handles standard ABR packaging with zero infrastructure management; and Google Cloud Batch on Spot GPUs unlocks elastic weekend GPU bursts at 60–91% Spot discounts with automatic preemption retries from checkpoints—charging $0 when queues empty Monday–Wednesday.
- [ ] Purchase 3-year Compute Engine Committed Use Discounts (CUDs) for 400 A100 GPU VMs in a regional Managed Instance Group sized for Saturday peak concurrency.
  > Fails FinOps constraint: Committing to 24/7 3-year CUDs sized for an 8x weekend spike forces Vanguard to pay round-the-clock for massive GPU capacity that sits >80% idle Monday through Wednesday.
- [ ] Trigger synchronous Cloud Run Functions directly on `OBJECT_FINALIZE` to run software CPU `ffmpeg` transcoding on `150 GB` 4K masters within a single function invocation.
  > Fails technical constraints: Multi-hour 4K AV1/HDR encoding exceeds serverless function execution timeouts and lacks dedicated NVIDIA GPU hardware acceleration required for studio HDR profiles.
- [ ] Deploy a fixed GKE Standard cluster of 100 on-demand GPU nodes polling a Cloud SQL job table every second via `SELECT ... FOR UPDATE`.
  > Fails constraints: Fixed on-demand GPU nodes waste Monday–Wednesday budget and still cap weekend burst ceiling, while high-frequency SQL polling re-introduces database contention compared to native Pub/Sub push/pull queuing.

---

### Question 3 — Studio FIPS 140-3 Level 3 DRM Custody & Anti-Piracy Edge Delivery

To pass Hollywood studio security audits, Vanguard must move DRM root keys out of Kubernetes `Secret` manifests into **FIPS 140-3 Level 3** validated hardware, maximize global 4K segment cache-hit ratios well above `54%`, and block pirate forum hotlinking of `.m4s` video segments. Which architecture satisfies every studio and CTO mandate?

- [x] Store master DRM keys in Cloud HSM (Cloud KMS with `protection-level=hsm`), store short-lived service credentials in Secret Manager accessed via Workload Identity, and deliver ABR segments through Media CDN protected by dual-token edge Signed URLs/Signed Cookies and Google Cloud Armor on license APIs.
  > Correct: Cloud HSM executes cryptographic key operations strictly inside FIPS 140-3 Level 3 validated hardware; Secret Manager + Workload Identity eliminates plaintext K8s secrets; and Media CDN leverages YouTube's global edge cache footprint for massive video offload while enforcing edge token validation against hotlinking.
- [ ] Enable software-backed Cloud KMS Customer-Managed Encryption Keys (`protection-level=software`) on the Cloud Storage origin bucket and enable Cloud CDN with public `Cache-Control: public, max-age=86400` headers.
  > Fails three constraints: Software Cloud KMS keys are FIPS 140-3 Level 1 (failing the studio Level 3 hardware HSM audit), Cloud CDN is optimized for web/API assets rather than petabyte-scale streaming media offload compared to Media CDN, and unauthenticated public cache headers permit unrestricted pirate hotlinking.
- [ ] Deploy Cloud External Key Manager (Cloud EKM) pointing back to an on-premises key server in Burbank and serve video streams directly from Multi-Region Cloud Storage buckets via Signed URLs without a CDN.
  > Fails constraints: Burbank is being evacuated and sits behind a congested 1 Gbps link (adding external EKM latency/availability risk), and serving 18M viewers directly from Cloud Storage without Media CDN incurs massive origin egress charges and high international rebuffering.
- [ ] Encrypt Kubernetes `Secret` manifests using SealedSecrets in Git and deploy regional NGINX caching proxies on Compute Engine VMs in six regions.
  > Fails constraints: SealedSecrets still decrypt into plaintext etcd/pod memory without FIPS 140-3 Level 3 HSM key isolation, and self-managed NGINX VMs add operational toil while underperforming Media CDN's global POP cache hierarchy.

---

### Question 4 — FinOps Storage Strategy for 4.2 PB Mezzanine Masters

Clara Lindqvist (VP of FinOps) notes that `90%` of 4K ProRes mezzanine masters are never read again after initial ABR packaging, yet editorial teams unpredictably pull older masters months later for director's-cut remasters. She explicitly refuses to pay per-GB data retrieval fees or early-deletion penalties. How should you configure the Cloud Storage bucket holding the `4.2 PB` mezzanine library?

- [x] Store the mezzanine masters in a Cloud Storage bucket with **Autoclass** enabled.
  > Correct: Cloud Storage Autoclass automatically transitions untouched objects from Standard down through Nearline, Coldline, and Archive based on actual last-access timestamps, instantly promotes re-read objects back to Standard for remastering, and charges **zero retrieval fees and zero early-deletion penalties**.
- [ ] Configure an Object Lifecycle Management rule transitioning all mezzanine objects to **Archive** storage class 24 hours after upload creation.
  > Fails Clara's explicit FinOps constraint: Standard Archive storage enforces a **365-day minimum storage duration** and per-GB retrieval charges; whenever editors pull a 150 GB film within its first year (or re-read archival titles), Vanguard pays steep retrieval and early-deletion surcharges.
- [ ] Keep all 4.2 PB of mezzanine masters permanently in **Multi-Region Standard** storage to guarantee zero retrieval fees whenever editors request a remaster.
  > Fails FinOps constraint: Paying hot Multi-Region Standard rates indefinitely on 3.8+ PB of cold archival masters wastes hundreds of thousands of dollars annually when 90% of assets are cold.
- [ ] Mount a **Filestore Enterprise** 4.5 PB NFS share across all editing and transcoding workloads so editors can read files via POSIX paths without per-GB retrieval fees.
  > Fails scale and FinOps constraints: Filestore Enterprise is high-cost SSD-backed regional NAS designed for low-latency shared POSIX workloads—not multi-petabyte cold media archiving (`>10x` costlier than Cloud Storage Autoclass).

---

### Question 5 — Automated 28-Language Localization & Semantic Scene Discovery

Julianne Sato wants to cut Vanguard's 4-day manual editorial bottleneck down to minutes upon upload—automatically generating frame-accurate scene chapters, 28-language closed captions, and semantic catalog search so viewers can query natural-language themes (*"uplifting underdog cycling documentary in the Alps"*). Which Google Cloud AI pipeline delivers this with minimal ML engineering overhead?

- [x] Trigger an event-driven Cloud Run worker via Eventarc upon upload completion that passes the Cloud Storage `gs://` video URI directly to **Vertex AI Gemini** multimodal models to extract timestamped chapters, safety metadata, and 28-language transcripts, then index the structured metadata and embeddings into **Vertex AI Search**.
  > Correct: Vertex AI Gemini natively processes long-context video and audio frames directly from Cloud Storage URIs in a single multimodal pass—generating scene chapters and multilingual subtitles without custom model training—while Vertex AI Search delivers managed hybrid semantic + keyword discovery out of the box.
- [ ] Hire an MLOps team to label 500,000 video clips and train a custom PyTorch multimodal transformer from scratch on a 64-node A100 GKE cluster, storing output tags in Cloud SQL MySQL for `FULLTEXT` search.
  > Fails time-to-market, cost, and semantic constraints: Training foundation vision-language models from scratch is prohibitively expensive and slow when Gemini multimodal APIs solve video understanding natively, and MySQL `FULLTEXT` cannot perform vector semantic similarity search.
- [ ] Use Vision API frame-by-frame `LABEL_DETECTION` on 10,000 extracted JPEG stills per movie, translate individual noun labels with Translation API Basic, and run `LIKE '%keyword%'` queries in BigQuery.
  > Fails functional and architectural constraints: Disconnected per-frame object nouns lose spoken dialogue, narrative arc, and temporal scene boundaries needed for subtitles and chaptering, and BigQuery full-table `LIKE` scans are neither low-latency user search nor semantic vector retrieval.
- [ ] Export uploaded videos to Google Workspace Drive and use manual human reviewers assisted by BigQuery ML linear regression models to predict subtitle timestamps.
  > Fails constraint: Linear regression cannot transcribe or translate 28-language audio/video, leaving the 4-day manual human bottleneck intact.

---

### Question 6 — High-Velocity Viewer QoE Telemetry Pipeline for 18M Viewers (Choose two)

During Friday night premieres, concurrency spikes **12x** as millions of smart TVs and mobile players emit JSON Quality-of-Experience (QoE) beacons every 10 seconds (time-to-first-frame, rebuffer ratio, CDN POP ID, bitrate switches). Currently, writing directly to a PostgreSQL VM locks tables and drops data. Vanguard wants real-time NOC alerting on regional CDN rebuffering plus sub-second executive Looker dashboards at minimal BigQuery scan cost. Which **two** design elements should you implement? *(Choose two.)*

- [x] Ingest player QoE beacons through an autoscaling HTTPS collector publishing into **Pub/Sub**, and use a **Dataflow** streaming pipeline (BigQuery Storage Write API) to compute 1-minute sliding-window regional rebuffer anomalies while streaming enriched events into **BigQuery**.
  > Correct: Pub/Sub absorbs 12x premiere-night telemetry bursts without backpressure on player clients, and Dataflow provides exactly-once streaming window aggregations for instant NOC rebuffer alerting alongside high-throughput BigQuery Storage Write API ingestion.
- [x] Time-partition the BigQuery QoE table by `event_timestamp` (hourly or daily), cluster by `cdn_region` and `title_id`, enforce `require_partition_filter = true`, and enable **BigQuery BI Engine** beneath Looker dashboards.
  > Correct: Partitioning + clustering prunes scanned bytes dramatically for regional/title QoE slices (`require_partition_filter` prevents accidental multi-terabyte full scans), and BI Engine caches hot aggregates in memory for sub-second Looker responsiveness.
- [ ] Configure the 18 million mobile and smart-TV players to open direct JDBC connections via Cloud SQL Auth Proxy into a Cloud SQL Enterprise Plus PostgreSQL primary instance.
  > Fails scale and security constraints: Opening millions of concurrent client connections directly from untrusted consumer devices to a relational OLTP primary exhausts connection pools, exposes database endpoints, and repeats the exact OLTP row-locking anti-pattern for append-only telemetry.
- [ ] Write every raw 10-second player heartbeat as a separate document in Firestore in Datastore mode and run unindexed collection-wide aggregation queries from Looker every 5 seconds.
  > Fails workload-fit and cost constraints: High-frequency global OLAP aggregations across billions of append-only time-series beacons in a document database incur massive per-document read/write costs compared to Pub/Sub -> Dataflow -> BigQuery.
- [ ] Store raw JSON beacons in unpartitioned BigQuery tables and schedule `SELECT *` materialized refreshes across the entire 3-year table history every 30 seconds using on-demand query pricing.
  > Fails FinOps constraint: Unpartitioned `SELECT *` full-table scans every 30 seconds under on-demand TB-scanned pricing generate runaway BigQuery compute bills.

---

### Question 7 — Principal-Architect Trade-Off Defense: Hybrid Transcode & Dual-CDN Selection

Vanguard's engineering leads ask two sharp design questions during architecture review:
1. *"Why split video transcoding between **Transcoder API** and **Google Cloud Batch on Spot GPUs** instead of standardizing 100% on one or the other?"*
2. *"We already use **Cloud CDN** in front of our Global External Application Load Balancer for our Next.js web app and REST catalog APIs—why deploy **Media CDN** separately for video streaming segments?"*

Write a concise Principal-Consultant defense addressing both architectural boundaries (managed simplicity vs. custom AV1/GPU shader flexibility + Spot cost economics; web/API edge caching vs. YouTube-grade streaming cache offload and edge manifest tokenization).

<textarea placeholder="Defend (1) Transcoder API vs. Google Cloud Batch on Spot GPUs by workload tier, and (2) Media CDN vs. Cloud CDN across payload profile, cache hierarchy offload, and studio DRM/edge token security..."></textarea>
