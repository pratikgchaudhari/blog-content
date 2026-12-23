---
title: AWS Explained - A Field Guide to Its Services and the Use Cases They Serve
date: 2026-12-20
summary: A guide to Amazon Web Services that explains the major offerings in compute, storage, databases, networking, messaging, analytics, AI, security and operations, what each one is for, and how to choose between them.
tag: aws, cloud-computing, system-design, serverless, devops
draft: false
related: kubernetes-basics,message-queues-a-field-guide-to-the-options-out-there,load-balancing-explained,how-dns-works,how-docker-works-internally,microservices-vs-monolithic-architecture
---

## Introduction

Amazon Web Services has well over 200 services, and the console's service menu reads like a dictionary of jargon: Fargate, Kinesis, Glue, Lattice, Macie, Outposts. Most teams use fewer than twenty of them. The hard part isn't learning every service. It is knowing which handful fits the problem in front of you, what each one costs you in money and operational effort, and which ones you can safely ignore.

This guide is a map. It walks through AWS by category (compute, storage, databases, networking, application integration, analytics, AI, security, operations, developer tooling, migration and a few specialist areas). For each service it covers what the service is, how it behaves, the use cases it was built for, and the traps people fall into. Code examples use Python with `boto3`, the AWS CLI and the AWS CDK in TypeScript, with realistic names: orders, invoices, payments.

It also covers something most AWS overviews skip: AWS retires services. In 2024–2026 it moved dozens of products into maintenance or shut them down, including App Runner, Kendra, Pinpoint, Snowball Edge and QLDB. A guide that still recommends those as a default is out of date, so there is a section listing what to avoid for new work and what replaced it.

The facts here reflect AWS as of December 2026, just after re:Invent 2026. Limits and prices change often. Treat the numbers as orientation and check the service's documentation page before you design around one.

## How AWS is organised

Before the services, a few concepts that show up in almost every design decision.

### Regions, Availability Zones and edge locations

A **Region** is a geographic area (`us-east-1` in Northern Virginia, `eu-central-1` in Frankfurt, `ap-south-1` in Mumbai) that is fully independent of other Regions. As of late 2026 AWS lists 39 Regions with 123 Availability Zones, and more announced (Saudi Arabia and Chile among them). Data stays in the Region you put it in unless you move it, which matters for latency, data-residency law and disaster recovery.

An **Availability Zone (AZ)** is one or more data centres with independent power, cooling and networking, connected to the other AZs in its Region by low-latency links. Most Regions have three or more. The standard high-availability pattern on AWS is "spread across at least two AZs": a load balancer in front of instances in different AZs, or a database with a standby in a second AZ. An AZ outage then degrades capacity rather than taking you down.

Beyond Regions there are several smaller footprints:

| Footprint | What it is | Use it for |
| --- | --- | --- |
| Edge locations / Points of Presence | Hundreds of sites in cities worldwide that run CloudFront, Route 53 and Global Accelerator | Caching content and terminating connections close to users |
| Local Zones | A small extension of a Region in a metro area (43 listed in 2026) | Single-digit-millisecond latency to users in that city: game servers, media rendering, real-time trading front ends |
| Wavelength Zones | AWS compute inside telecom carriers' 5G networks | Mobile edge applications: AR, connected vehicles, live video analytics |
| Outposts | AWS-managed racks or servers installed in your own data centre | Workloads that must stay on premises for latency or regulation but should use AWS APIs |
| Dedicated Local Zones and AI Factories | AWS infrastructure built for one customer (often a government) on their premises | Sovereign cloud requirements and on-premises AI at scale |

Some services are **global** rather than regional: IAM, Route 53, CloudFront, Organizations and WAF for CloudFront. Everything else you create lives in one Region, and the console only shows you the Region you have selected, which is the source of many "where did my instance go?" moments.

### The shared responsibility model

AWS secures the cloud (data centres, hardware, the hypervisor, the managed service software). You secure what you put in the cloud (IAM permissions, network rules, encryption settings, patching the OS on your EC2 instances, your application code). The higher up the stack a service sits, the more AWS takes on:

| Service style | AWS handles | You handle |
| --- | --- | --- |
| EC2 (infrastructure) | Hardware, hypervisor, physical network | OS patches, runtime, app, firewall rules, scaling, backups |
| RDS / ECS on Fargate (managed platform) | Plus the OS, engine or container host patching, failover mechanics | Schema, queries, parameters, network access, IAM, data |
| Lambda / DynamoDB / S3 (serverless) | Plus capacity, scaling and most availability | Code, data model, permissions, cost controls |

Almost every AWS security incident you read about is on the customer side of that line: a public S3 bucket, an access key committed to GitHub, an over-broad IAM role.

### Accounts and organisations

An **AWS account** is the hard boundary for billing, quotas and blast radius. Mature setups don't put everything in one account. They use **AWS Organizations** to group many accounts (one per environment, team or workload), apply guardrails centrally, and pay one consolidated bill. A typical layout: a management account that only does billing and governance, a security account, a log-archive account, a shared-networking account, and separate dev, staging and production accounts per workload. **AWS Control Tower** sets up that "landing zone" for you.

### How you pay

AWS's pricing has a few recurring shapes:

- **On-demand**: pay per second, hour, request or GB with no commitment. The default.
- **Commitments**: Savings Plans (commit to a dollar-per-hour spend on compute for one or three years, for up to about 72% off) and Reserved Instances (the older, more specific form, still used for RDS, ElastiCache, OpenSearch and Redshift).
- **Spot**: spare EC2 capacity at up to 90% off, which AWS can reclaim with a two-minute warning.
- **Serverless metering**: pay per request and per unit of duration or capacity actually used, often scaling to zero.
- **Data transfer**: data into AWS is free; data out to the internet, between Regions, and in some cases between AZs is charged. This is the line item that surprises people most.

New accounts created after July 15, 2025 get the reworked Free Tier: up to $200 in credits and a "free plan" for six months, on top of the always-free allowances some services have (for example a million Lambda requests a month). Set up **AWS Budgets** alerts on day one regardless.

### How you talk to AWS

Every service is an API. The console, the CLI, the SDKs, CloudFormation, the CDK and Terraform all call the same APIs, signed with credentials from IAM. That has a practical consequence: anything you can click, you can script, and anything you script can be reviewed in a pull request. Infrastructure as code is covered later; the CLI looks like this:

```bash
# Who am I, and which account and role are these credentials for?
aws sts get-caller-identity

# List running instances in one Region, showing only IDs and types
aws ec2 describe-instances \
  --region eu-central-1 \
  --filters "Name=instance-state-name,Values=running" \
  --query "Reservations[].Instances[].[InstanceId,InstanceType]" \
  --output table
```

## Compute

Compute on AWS spans a spectrum from "rent a virtual machine and do everything yourself" to "upload a function and AWS runs it when an event arrives". The further right you go, the less you manage and the less control you have.

| Service | Unit you deploy | You manage | Scales to zero | Typical fit |
| --- | --- | --- | --- | --- |
| EC2 | Virtual machine | OS and everything above | No | Full control, special hardware, long-running servers |
| Lightsail | Virtual private server bundle | OS and app | No | Small sites, simple apps, fixed monthly price |
| Elastic Beanstalk | Application bundle on EC2 | App and config | No | Classic web apps without writing infrastructure code |
| ECS on EC2 / Fargate | Container task | Container image, task definition | Fargate: per task | Containerised services and jobs |
| EKS | Kubernetes pod | Kubernetes manifests, add-ons | With Karpenter or Fargate | Teams standardised on Kubernetes |
| Lambda | Function | Code and configuration | Yes | Event-driven and spiky workloads |
| AWS Batch | Batch job | Job definition | Yes | Large queues of compute jobs |

### Amazon EC2

**Elastic Compute Cloud** is the original virtual machine service and still the foundation that many other services run on. You pick an **AMI** (Amazon Machine Image: an OS plus whatever you baked in), an **instance type**, a subnet, a security group and storage, and you get a VM in under a minute.

**Instance types** follow a naming scheme: `m7g.xlarge` is family `m` (general purpose), generation 7, `g` for Graviton (AWS's Arm processor), size `xlarge`. Other letters mark the processor or a feature: `i` for Intel, `a` for AMD, `d` for local NVMe disk, `n` for extra network bandwidth, `e` for extra memory or storage.

| Family | Optimised for | Examples of use |
| --- | --- | --- |
| `t` (burstable) | Low baseline CPU with credits for bursts | Dev boxes, small sites, low-traffic services |
| `m` (general purpose) | Balanced CPU and memory | Web and application servers, most services |
| `c` (compute optimised) | High CPU per GB of memory | Batch processing, video encoding, game servers, high-throughput APIs |
| `r`, `x`, `u` (memory optimised) | Large memory | In-memory caches, large JVM heaps, SAP HANA, analytics |
| `i`, `d` (storage optimised) | Fast local NVMe | Self-managed databases, Kafka, search clusters |
| `p`, `g` (accelerated) | NVIDIA GPUs | Model training and inference, rendering |
| `trn`, `inf` | AWS Trainium and Inferentia chips | Lower-cost training and inference |
| `mac` | Apple hardware | Building and testing iOS and macOS apps |
| `hpc` | High-performance computing | Tightly coupled simulations |

Two pieces of AWS engineering are worth knowing about because they explain EC2's performance and pricing:

- **Nitro** is AWS's hardware and hypervisor platform. Networking, storage and security run on dedicated cards rather than on the host CPU, so nearly all of the CPU goes to your VM. It also enables bare-metal instances and **Nitro Enclaves**, isolated environments for processing secrets such as private keys or payment data.
- **Graviton** is AWS's Arm-based CPU. Graviton instances usually cost less than comparable x86 instances and often run faster per dollar. Graviton4 is widely available, and Graviton5 arrived at re:Invent 2025 (M9g) with more families announced at re:Invent 2026. Java, Python, Node.js, Go and .NET workloads typically move over with a rebuild of the container image for `arm64`. Native dependencies and old binaries are the usual blockers.

**Purchasing options** matter as much as instance choice:

| Option | Discount vs on-demand | Commitment | Use for |
| --- | --- | --- | --- |
| On-demand | None | None | Unpredictable or short-lived workloads |
| Compute Savings Plans | Up to ~66% | $/hour for 1 or 3 years, any family, Region, OS; also covers Fargate and Lambda | Your steady baseline |
| EC2 Instance Savings Plans | Up to ~72% | $/hour for one family in one Region | A baseline you are sure won't change family |
| Spot | Up to ~90% | None, but can be interrupted with 2 minutes' notice | Stateless, fault-tolerant work: CI, batch, rendering, scaling workers |
| Dedicated Hosts | n/a | Physical server for you | Per-socket or per-core licensing (Windows Server, SQL Server, Oracle) |
| Capacity Reservations / Capacity Blocks | n/a | Reserve capacity in an AZ, or GPUs for a set window | Guaranteeing capacity for a launch or a training run |

**EC2 Auto Scaling** keeps a group of instances at the right size. You define a launch template, a minimum, maximum and desired count, and scaling policies: target tracking ("keep average CPU at 50%"), step scaling, scheduled scaling ("scale up at 8:00 on weekdays") or predictive scaling, which learns daily patterns. Auto Scaling groups also replace unhealthy instances automatically, which is the main reason to use one even at a fixed size.

**When to choose EC2**: you need a specific OS or kernel, GPUs or special hardware, software licensed per host, long-running stateful servers you manage yourself (a self-hosted database, a game server, a legacy app), or the lowest unit cost at steady high utilisation.

**Pitfalls**:

- Leaving instances running. Use Auto Scaling, schedules or Instance Scheduler for dev environments.
- Opening SSH (port 22) to `0.0.0.0/0`. Use **Systems Manager Session Manager** instead: a shell in the browser or CLI, with no inbound port, no key pairs and full audit logging.
- Storing data on the instance store (local NVMe) and losing it when the instance stops. Instance store is ephemeral; EBS volumes persist.
- Treating instances as pets. Bake AMIs or use user data so any instance can be replaced.

### Amazon Lightsail

Lightsail is a simplified VPS product: a fixed monthly bundle of a VM, SSD storage, data transfer and a static IP, with one-click blueprints for WordPress, LAMP, Node.js and similar. It also offers managed databases, load balancers, object storage and a CDN, all at flat prices. It is good for personal sites, small business apps and prototypes where predictability beats flexibility. It doesn't integrate as deeply with the rest of AWS (VPC peering exists, but most enterprise features don't), so move to EC2 or containers when you outgrow it.

### AWS Elastic Beanstalk

Beanstalk takes an application bundle (a JAR, a Python app, a Docker image) and provisions the EC2 instances, Auto Scaling group, load balancer and monitoring for you, using platform versions for Java, .NET, Node.js, Python, PHP, Ruby, Go and Docker. You keep access to the underlying resources. It suits teams running a classic web app who want managed deployment without writing infrastructure code. For new container-based apps, ECS Express Mode (below) is the more modern path.

### Containers: ECR, ECS, Fargate and EKS

If you are new to containers, the post "[How Docker Works Internally](/blog/how-docker-works-internally)" explains what an image and a container really are. On AWS there are four pieces:

- **Amazon ECR (Elastic Container Registry)** stores your images. It scans them for vulnerabilities, replicates across Regions, and supports pull-through caches for Docker Hub, GitHub and other public registries so builds don't hit rate limits.
- **Amazon ECS (Elastic Container Service)** is AWS's own container orchestrator. You define a **task definition** (images, CPU, memory, environment, IAM role, ports) and a **service** that keeps N copies running behind a load balancer and replaces failed ones. ECS is simpler than Kubernetes and deeply integrated with IAM, ALB, CloudWatch and Service Connect for service-to-service traffic.
- **AWS Fargate** is a launch type for ECS (and EKS) where you don't manage any EC2 instances: each task gets its own isolated micro-VM, sized from 0.25 vCPU up to 16 vCPU and 120 GB of memory, billed per second. Fargate Spot runs interruptible tasks at a large discount.
- **Amazon EKS (Elastic Kubernetes Service)** runs a managed, upstream-conformant Kubernetes control plane. You run workloads on managed node groups, on Fargate, or with **EKS Auto Mode**, which (since late 2024) manages nodes, scaling with Karpenter, load balancers, storage drivers and upgrades for you. EKS Anywhere and EKS Hybrid Nodes extend the same control to your own hardware.

**ECS Express Mode**, launched in late 2025, is the quickest way to put a container on the internet: give it an image and it creates the ECS service, Fargate tasks, an Application Load Balancer with HTTPS, auto scaling and monitoring in one step, while leaving all of those resources visible and editable later. It is the replacement AWS recommends for **App Runner**, which stopped accepting new customers on April 30, 2026.

| Choose | When |
| --- | --- |
| ECS Express Mode | A web service or API from a container image, with sensible defaults and minimal setup |
| ECS on Fargate | Most containerised services and scheduled jobs where you want no servers and full control of the configuration |
| ECS on EC2 | GPUs, very high steady utilisation (cheaper per vCPU), or daemons that need host access |
| EKS | You already know Kubernetes, need its ecosystem (Helm, operators, service meshes, Argo CD), or want portability across clouds and on-premises |

A common mistake is choosing EKS because "everyone uses Kubernetes" when the team has two services and no platform engineers. Kubernetes is powerful, but you still own upgrades, add-ons, policy and the learning curve (see "[Kubernetes Basics Explained](/blog/kubernetes-basics)" for what that involves). ECS is often the better default on AWS for small and medium teams.

### AWS Lambda

Lambda runs your function in response to an event and bills per request and per millisecond of execution, multiplied by the memory you allocate (from 128 MB to 10,240 MB; CPU scales with memory). There are no servers to manage and no cost when nothing is happening.

How it works inside: each function runs in a **Firecracker micro-VM**. The first request to a new execution environment pays a **cold start** while the runtime boots and your initialisation code runs, typically from under 100 ms for a small Python or Node.js function to a second or more for a large JVM app. After that the environment is reused for subsequent requests (a warm start), so connections and clients created outside the handler survive between invocations. Each environment handles one request at a time; concurrency means more environments.

Ways to invoke a function:

| Invocation model | Sources | Behaviour |
| --- | --- | --- |
| Synchronous | API Gateway, Function URLs, ALB, SDK `Invoke` | Caller waits for the result; errors go back to the caller |
| Asynchronous | S3 events, SNS, EventBridge | Lambda queues the event, retries twice on error, then sends it to a failure destination or DLQ |
| Event source mapping (polling) | SQS, Kinesis, DynamoDB Streams, MSK, Amazon MQ | Lambda polls the source and invokes your function with batches |

Key limits to design around: a maximum timeout of **15 minutes** per invocation, a request and response payload of 6 MB for synchronous calls (larger with response streaming), up to 10 GB of ephemeral `/tmp` storage, and a per-Region concurrency quota (1,000 by default, raisable).

Features worth knowing:

- **SnapStart** (Java, Python and .NET) snapshots an initialised environment and restores it, cutting cold starts dramatically for heavy runtimes.
- **Provisioned concurrency** keeps environments warm for latency-critical paths, at a fixed hourly cost.
- **Layers** and **container images** (up to 10 GB) package dependencies.
- **Lambda durable functions** (re:Invent 2025) let a function checkpoint its progress, wait for an external event or a human approval, and resume, with a workflow lasting up to a year, without moving to Step Functions.
- **Lambda Managed Instances** (re:Invent 2025) run Lambda functions on EC2 instances in your account that AWS manages, which gives access to specific instance types and EC2 pricing models for steady, high-volume functions while keeping the Lambda programming model.

Here is a realistic SQS-triggered function that processes order events and reports **partial batch failures**, so one bad message doesn't make Lambda retry the whole batch (this requires `ReportBatchItemFailures` to be enabled on the event source mapping):

```python
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class InvalidOrder(Exception):
    pass


def process_order(order: dict) -> None:
    if order.get("amount", 0) <= 0:
        raise InvalidOrder(f"order {order.get('orderId')} has no positive amount")
    # Charge the payment, reserve stock, write to DynamoDB...
    logger.info("processed order %s for %.2f", order["orderId"], order["amount"])


def handler(event, context):
    failures = []
    for record in event["Records"]:
        try:
            process_order(json.loads(record["body"]))
        except Exception:
            logger.exception("failed message %s", record["messageId"])
            failures.append({"itemIdentifier": record["messageId"]})
    # Only the failed messages go back to the queue; the rest are deleted.
    return {"batchItemFailures": failures}


if __name__ == "__main__":
    sample = {"Records": [
        {"messageId": "m-1", "body": json.dumps({"orderId": "ord-1001", "amount": 49.90})},
        {"messageId": "m-2", "body": json.dumps({"orderId": "ord-1002", "amount": 0})},
    ]}
    print(handler(sample, None))
    # {'batchItemFailures': [{'itemIdentifier': 'm-2'}]}
```

**Use Lambda for**: APIs with uneven traffic, reacting to S3 uploads (thumbnails, virus scans, parsing CSVs), queue and stream consumers, scheduled jobs, glue between services, chatbots and webhooks.

**Avoid or reconsider Lambda when**: work runs longer than 15 minutes per unit (use Fargate, Batch or durable functions), traffic is steady and high (containers or Managed Instances are usually cheaper), you need long-lived connections like WebSockets held in process (use API Gateway WebSockets or containers), or latency budgets can't absorb cold starts and you won't pay for provisioned concurrency.

**Pitfalls**:

- Opening a new database connection per invocation. Thousands of concurrent environments can exhaust a relational database's connections; use **RDS Proxy**, create clients outside the handler, or use DynamoDB.
- Recursive loops: a function that writes to the same S3 bucket that triggers it. Lambda now detects and stops some recursive loops, but use separate prefixes or buckets.
- Forgetting that asynchronous and polling invocations are **at-least-once**. Make handlers idempotent.
- Letting one function grow into a monolith with dozens of routes, or splitting into hundreds of tiny functions. Group by bounded context.

### AWS Batch

Batch runs containerised jobs from queues on EC2, Spot or Fargate, scaling the compute up when jobs arrive and to zero when the queue drains. It handles job dependencies, array jobs (one definition, thousands of indexed runs), retries and multi-node parallel jobs. Use it for genomics pipelines, financial risk simulations, media transcoding and ML preprocessing: anything that looks like "run this container 50,000 times with different inputs".

### Other compute options

- **AWS ParallelCluster** builds HPC clusters with Slurm for tightly coupled simulations (computational fluid dynamics, weather modelling), often with **Elastic Fabric Adapter** networking.
- **Amazon WorkSpaces** gives you virtual desktops (covered under end-user computing).
- **VMware Cloud on AWS** and **Amazon Elastic VMware Service** run VMware environments on AWS hardware for data-centre exits that can't re-platform yet.

## Storage

AWS has three storage models, and picking the wrong one is a common early mistake:

| Model | Service | Accessed as | Attached to | Analogy |
| --- | --- | --- | --- | --- |
| Object | S3 | HTTP API, whole objects by key | Anything with network access | An infinitely large key-value store for files |
| Block | EBS | A raw disk device | One EC2 instance (or a few, with Multi-Attach) | A hard drive |
| File | EFS, FSx | NFS or SMB file system | Many instances and containers at once | A shared network drive |

### Amazon S3

**Simple Storage Service** is AWS's oldest service (2006) and probably its most important. You store **objects** (any bytes, up to 50 TB each since late 2025) under **keys** in **buckets**. S3 is designed for 99.999999999% (eleven nines) durability by storing data redundantly across at least three AZs, and since December 2020 it has been **strongly consistent**: a read after a successful write returns the new object.

What S3 is used for is almost everything: static website assets, user uploads, backups, logs, data lakes, ML training data, software artefacts, Terraform state, and the storage layer behind many other AWS services.

**Storage classes** trade retrieval cost and speed for storage price:

| Class | Retrieval | Minimum duration | Use for |
| --- | --- | --- | --- |
| S3 Standard | Milliseconds | None | Frequently accessed data |
| S3 Intelligent-Tiering | Milliseconds (optional archive tiers are slower) | None | Unknown or changing access patterns; moves objects between tiers automatically for a small monitoring fee |
| S3 Express One Zone | Single-digit milliseconds, single AZ | 1 hour | Latency-sensitive hot data: ML training, interactive analytics |
| S3 Standard-IA | Milliseconds, per-GB retrieval fee | 30 days | Infrequently accessed but needed fast: older documents, DR copies |
| S3 One Zone-IA | Milliseconds, single AZ | 30 days | Re-creatable infrequent data |
| S3 Glacier Instant Retrieval | Milliseconds | 90 days | Archives accessed a few times a year that still need instant access (medical images) |
| S3 Glacier Flexible Retrieval | Minutes to hours | 90 days | Backups and archives |
| S3 Glacier Deep Archive | Within 12 hours | 180 days | Compliance archives kept for years |

**Lifecycle rules** move objects between classes or delete them after a set time: for example, logs go to Standard-IA after 30 days, Glacier after 90 and are deleted after 400.

Features you will meet:

- **Versioning** keeps every version of an object; combine with lifecycle rules to expire old versions. **Object Lock** adds write-once-read-many retention for compliance and ransomware protection.
- **Block Public Access** is on by default for new buckets. Keep it on and serve public content through CloudFront.
- **Presigned URLs** give time-limited access to a single object without making the bucket public. This is the standard pattern for browser uploads and downloads.
- **Replication** (same-Region or cross-Region) copies objects to another bucket for compliance, latency or DR.
- **Event notifications** to Lambda, SQS, SNS or EventBridge on object creation or deletion.
- **Conditional writes** (`If-None-Match`, `If-Match`) let you implement "create only if absent" and optimistic concurrency directly on S3.
- **S3 Tables** store data as Apache Iceberg tables with automatic compaction, which makes S3 a first-class analytics table store.
- **S3 Vectors** (generally available since late 2025) stores and queries vector embeddings directly in S3 at a much lower cost than a dedicated vector database, which suits large RAG corpora where queries can tolerate around 100 ms.
- **S3 Metadata** keeps queryable tables of object metadata, so you can find objects with SQL instead of listing buckets.
- **Access Points** give different applications their own named entry points and policies into a shared bucket.

A typical upload flow in Python: the backend creates a presigned URL, and the browser uploads directly to S3, so large files never pass through your servers.

```python
import boto3
from botocore.config import Config

s3 = boto3.client("s3", region_name="eu-central-1",
                  config=Config(signature_version="s3v4"))


def invoice_upload_url(customer_id: str, invoice_id: str) -> str:
    """Return a URL the browser can PUT a PDF to for the next 10 minutes."""
    return s3.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": "acme-invoices-prod",
            "Key": f"customers/{customer_id}/invoices/{invoice_id}.pdf",
            "ContentType": "application/pdf",
        },
        ExpiresIn=600,
    )
```

**Pitfalls**:

- Making buckets public to serve a website. Use CloudFront with Origin Access Control instead.
- Millions of tiny objects. Per-request charges and per-object overheads add up; batch small records into larger files (Parquet for analytics).
- Forgetting that `ListObjects` is slow for huge buckets. Design key prefixes so you can list a narrow range, or use S3 Inventory or S3 Metadata.
- Paying for incomplete multipart uploads forever. Add a lifecycle rule to abort them after a few days.
- Using S3 Select or S3 Object Lambda in new designs: both are closed to new customers. Use Athena or code in front of S3 instead.

### Amazon EBS

**Elastic Block Store** volumes are network-attached disks for EC2, replicated within one AZ. A volume lives in a single AZ and attaches to an instance in that AZ.

| Volume type | Media | Use for |
| --- | --- | --- |
| `gp3` | SSD, general purpose | The default: boot volumes, most databases and apps. Baseline 3,000 IOPS and 125 MiB/s at any size, with IOPS and throughput provisioned independently of size |
| `io2` Block Express | SSD, provisioned IOPS | Latency-sensitive databases needing very high, consistent IOPS (Oracle, SQL Server, SAP) and 99.999% durability |
| `st1` | HDD, throughput optimised | Big sequential reads: log processing, Kafka, data warehouses on EC2 |
| `sc1` | HDD, cold | Infrequently accessed sequential data at the lowest EBS price |

**Snapshots** are incremental, stored in S3 behind the scenes, and can be copied across Regions or used to create new volumes. **Data Lifecycle Manager** or **AWS Backup** schedule them. Always pick `gp3` over the older `gp2`: it is cheaper and its performance doesn't depend on volume size.

### Amazon EFS

**Elastic File System** is a managed NFS file system that grows and shrinks automatically and can be mounted by thousands of EC2 instances, ECS tasks, EKS pods and Lambda functions at once, across AZs. Storage classes (Standard, Infrequent Access, Archive) with lifecycle policies reduce cost. Use it for shared content (CMS uploads, home directories), container persistent volumes, and ML notebooks sharing datasets. It is Linux-only and has higher per-operation latency than local or EBS storage, so it isn't a good fit for databases.

### Amazon FSx

FSx provides fully managed versions of popular file systems when EFS's NFS semantics aren't what you need:

| FSx flavour | Use for |
| --- | --- |
| FSx for Windows File Server | SMB shares with Active Directory integration for Windows apps, home folders and .NET workloads |
| FSx for NetApp ONTAP | Lift-and-shift of NetApp workloads: NFS, SMB and iSCSI, snapshots, cloning, SnapMirror replication |
| FSx for Lustre | High-performance parallel file system for HPC and ML training, often linked to an S3 bucket |
| FSx for OpenZFS | Low-latency NFS with ZFS snapshots and clones, for migrating ZFS or Linux file servers |

### Moving and protecting data

- **AWS Backup** centrally schedules and retains backups across EC2, EBS, RDS, Aurora, DynamoDB, EFS, FSx, S3 and more, with cross-account and cross-Region copies and **Backup Vault Lock** for immutable backups. Put backups in a separate account so a compromised production account can't delete them.
- **AWS DataSync** copies large datasets between on-premises storage (NFS, SMB, HDFS), other clouds and AWS storage, with verification and scheduling.
- **AWS Storage Gateway** gives on-premises applications access to cloud storage through a local appliance: S3 File Gateway (NFS/SMB backed by S3), Volume Gateway (iSCSI) and Tape Gateway (virtual tapes for existing backup software).
- **AWS Transfer Family** runs managed SFTP, FTPS, FTP and AS2 endpoints in front of S3 or EFS, so partners who still send files by SFTP can drop them straight into your data pipeline.
- **Physical data transfer**: Snowball Edge reached end of support in November 2025 and Snowmobile in 2024. For bulk offline moves AWS now points to **Data Transfer Terminal** locations where you bring your own drives, alongside DataSync over Direct Connect for online transfer.

## Databases

AWS's database strategy is "purpose-built": instead of one database for everything, it offers a managed service per data model. That is a strength (each one is excellent at its job) and a trap (teams adopt five databases they then have to operate and keep consistent). Start with one relational database and one key-value store, and add others only when a workload clearly needs them.

| Data model | Service | Engine family | Typical use case |
| --- | --- | --- | --- |
| Relational | RDS | PostgreSQL, MySQL, MariaDB, Oracle, SQL Server, Db2 | Transactional business apps, ERP, anything needing joins and constraints |
| Relational, cloud-native | Aurora | MySQL- and PostgreSQL-compatible | Same, with higher throughput, faster failover and serverless scaling |
| Distributed SQL | Aurora DSQL | PostgreSQL-compatible | Active-active multi-Region transactional apps |
| Key-value and document | DynamoDB | AWS proprietary | High-scale apps with known access patterns: carts, sessions, user profiles, IoT state |
| In-memory | ElastiCache | Valkey, Redis OSS, Memcached | Caching, sessions, leaderboards, rate limiting |
| In-memory, durable | MemoryDB | Valkey, Redis OSS | A primary database with Redis-style data structures and microsecond reads |
| Document | DocumentDB | MongoDB API-compatible | JSON documents with MongoDB drivers |
| Wide-column | Keyspaces | Apache Cassandra-compatible | Cassandra workloads without running Cassandra |
| Graph | Neptune | Gremlin, openCypher, SPARQL | Fraud rings, recommendations, knowledge graphs, identity graphs |
| Time series | Timestream for InfluxDB | InfluxDB | Metrics, IoT telemetry, monitoring data |
| Search | OpenSearch Service | OpenSearch, Elasticsearch-compatible | Full-text search, log analytics, vector search |
| Data warehouse | Redshift | AWS (PostgreSQL heritage) | Analytical SQL over terabytes to petabytes (covered under analytics) |

### Amazon RDS

**Relational Database Service** runs standard database engines for you: provisioning, OS and engine patching, automated backups with point-in-time recovery (up to 35 days), monitoring, and failover. You choose an instance class and storage, and you still own the schema, indexes, queries and parameter tuning.

High availability and scale options:

- **Multi-AZ deployment**: a synchronous standby in another AZ. On failure, RDS flips the DNS endpoint to the standby, usually within one to two minutes. The standby doesn't serve reads.
- **Multi-AZ DB cluster** (MySQL and PostgreSQL): one writer and two readable standbys in three AZs, with faster failover, typically under 35 seconds.
- **Read replicas**: asynchronous copies (in-Region or cross-Region) to offload read traffic or serve as a DR copy that can be promoted.
- **RDS Proxy**: a managed connection pooler that absorbs connection storms from Lambda or autoscaling fleets and shortens failover for applications. If you want to understand why pooling matters, see "[Java Connection Pooling Libraries](/blog/java-connection-pooling-libraries)".
- **Blue/green deployments**: a synchronised copy of your production database for major version upgrades and schema changes, with a switchover that typically takes under a minute.

**Use RDS when** you want a standard engine, possibly for license or compatibility reasons (Oracle, SQL Server, Db2), or your workload is modest enough that Aurora's extra features don't pay for themselves.

### Amazon Aurora

Aurora is AWS's re-engineered relational database, compatible with MySQL and PostgreSQL. Its key idea is a **distributed storage layer**: data is stored as six copies across three AZs, and the database instances send only redo log records to storage instead of writing full pages. That gives:

- Fast, consistent replicas (up to 15 per cluster) that share the same storage, so replica lag is typically well under 100 ms.
- Failover usually in about 30 seconds, since a replica doesn't need to catch up.
- Storage that grows automatically in 10 GB increments up to very large sizes, without provisioning.
- Fast cloning (copy-on-write) for test environments and **Backtrack** (MySQL) to rewind a database in place.

Variants and features:

- **Aurora Serverless v2** scales capacity in fine-grained increments of Aurora Capacity Units (ACUs) within seconds, and can scale to zero ACUs when idle (since late 2024). Good for spiky or dev/test workloads and multi-tenant SaaS with uneven tenants.
- **Aurora Global Database** replicates to up to several secondary Regions with typically sub-second lag, for fast local reads and cross-Region disaster recovery with a recovery time in minutes.
- **Aurora I/O-Optimized** removes per-I/O charges for a higher storage price, which saves money when I/O is more than about a quarter of your Aurora bill.
- **Zero-ETL integrations** replicate Aurora data into Redshift (and other targets) continuously, without building pipelines.
- **Aurora PostgreSQL Limitless Database** shards a single logical PostgreSQL database horizontally for write-heavy workloads beyond one instance.
- At re:Invent 2026 AWS previewed **database branching** for Aurora PostgreSQL (isolated branches for developers and agents) and an Aurora-to-S3-Tables integration that replicates into Iceberg tables within minutes.

### Amazon Aurora DSQL

Aurora DSQL (generally available since May 2025) is a serverless, distributed SQL database with PostgreSQL compatibility. It is **active-active across Regions**: you can write in two Regions and get strongly consistent reads, with no failover step and no infrastructure to size. Under the hood it separates query processing, transaction ordering and storage, and uses optimistic concurrency control, so conflicting transactions abort and must be retried rather than waiting on locks.

Use it for globally distributed transactional systems that need high availability across Regions: payments, inventory, ledgers, multi-Region SaaS control planes. It supports a subset of PostgreSQL: check the compatibility list (foreign keys, some data types and extensions are restricted) before migrating an existing app, and design for transaction retries.

### Amazon DynamoDB

DynamoDB is a serverless key-value and document database that delivers single-digit-millisecond reads and writes at essentially any scale. It powers large parts of Amazon.com, and on Prime Day it handles tens of millions of requests per second.

How it works:

- A table has a **partition key** (and optionally a **sort key**). DynamoDB hashes the partition key to decide which storage partition holds the item, so the distribution of keys decides throughput.
- Items are up to **400 KB** and schemaless apart from the key attributes.
- You query by key or key range; anything else needs a **global secondary index (GSI)** or **local secondary index (LSI)**, or a full `Scan`, which is slow and expensive on large tables.
- Capacity modes: **on-demand** (pay per request, no planning; the right default for most new tables) or **provisioned** (set read and write capacity units, optionally auto-scaled; cheaper for steady, predictable load).
- Reads are eventually consistent by default; you can ask for strongly consistent reads within a Region.
- **Transactions** group up to 100 actions atomically across tables. **Conditional writes** implement optimistic locking and "insert if absent".
- **DynamoDB Streams** emit every change for 24 hours, which feeds Lambda for event-driven processing and change data capture.
- **Global tables** replicate a table across Regions with active-active writes. Multi-Region strong consistency is now available as an option alongside the default eventual consistency.
- **TTL** deletes expired items for free (sessions, idempotency keys, temporary tokens).
- **DAX** is an in-memory cache in front of DynamoDB for microsecond reads.
- **Point-in-time recovery**, on-demand backups and exports to S3 for analytics.

The central skill with DynamoDB is **designing for access patterns first**. You list the queries the application needs, then design keys (often several entity types in one table, called single-table design) so each query is a direct key lookup or range query. Here is an idempotent order write that refuses to overwrite an existing order:

```python
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.client("dynamodb", region_name="eu-central-1")


def create_order(customer_id: str, order_id: str, total_cents: int) -> bool:
    """Write the order once. Returns False if it already exists (a retry)."""
    try:
        dynamodb.put_item(
            TableName="orders",
            Item={
                "pk": {"S": f"CUSTOMER#{customer_id}"},
                "sk": {"S": f"ORDER#{order_id}"},
                "status": {"S": "PLACED"},
                "totalCents": {"N": str(total_cents)},
            },
            ConditionExpression="attribute_not_exists(pk)",
        )
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return False
        raise


def orders_for_customer(customer_id: str) -> list[dict]:
    """All orders of one customer, newest first (sort keys compare as strings)."""
    response = dynamodb.query(
        TableName="orders",
        KeyConditionExpression="pk = :pk AND begins_with(sk, :prefix)",
        ExpressionAttributeValues={
            ":pk": {"S": f"CUSTOMER#{customer_id}"},
            ":prefix": {"S": "ORDER#"},
        },
        ScanIndexForward=False,
    )
    return response["Items"]
```

**Use DynamoDB for** shopping carts, sessions, user profiles, game state, device state, idempotency keys, rate limits, metadata stores and any high-traffic access pattern known in advance.

**Avoid it for** ad hoc reporting and analytics (export to S3 and use Athena or Redshift), many-to-many relationships queried in unpredictable ways, or teams who can't commit to modelling access patterns up front.

**Pitfalls**:

- **Hot partitions**: a partition key like `status = "PENDING"` or today's date concentrates traffic on one partition. Use high-cardinality keys, or add a shard suffix to hot keys.
- Using `Scan` in request paths.
- Large items: a 300 KB item costs many capacity units per read. Store blobs in S3 and keep a pointer.
- Paginating wrongly: `Query` returns at most 1 MB per call; follow `LastEvaluatedKey`.

### Amazon ElastiCache and MemoryDB

**ElastiCache** runs managed in-memory engines: **Valkey** (the open-source Redis fork AWS now promotes, and priced lower than Redis OSS), **Redis OSS** and **Memcached**. Use it for caching database queries and rendered fragments, storing sessions, leaderboards with sorted sets, rate limiting, distributed locks and pub/sub. **ElastiCache Serverless** removes node sizing entirely. The post "[Caching Explained](/blog/caching-types-and-techniques)" covers caching patterns such as cache-aside and write-through in depth.

**MemoryDB** is a durable, Redis- and Valkey-compatible database: writes go to a multi-AZ transaction log before they are acknowledged, so it can be the system of record rather than a cache. Choose it when you want Redis data structures with database-grade durability; it also supports vector search.

### Amazon DocumentDB, Keyspaces and Neptune

- **DocumentDB** speaks the MongoDB API (drivers and most commands) on Aurora-style storage. Good for teams with MongoDB code who want an AWS-managed service; check feature compatibility for the operators and aggregation stages you use. MongoDB Atlas on AWS is the alternative when you need full MongoDB compatibility.
- **Keyspaces** is a serverless, Cassandra Query Language-compatible wide-column store, for migrating Cassandra workloads without running clusters.
- **Neptune** is a graph database supporting property graphs (Gremlin and openCypher) and RDF (SPARQL). **Neptune Analytics** loads graphs into memory for fast algorithms (PageRank, shortest path, community detection) and vector similarity. Use it for fraud detection (rings of accounts sharing devices and cards), recommendation engines, network topology and knowledge graphs for GenAI ("GraphRAG").

### Amazon Timestream

**Timestream for InfluxDB** is a managed InfluxDB for time-series data: metrics, IoT telemetry and monitoring with fast time-window queries. The original serverless **Timestream for LiveAnalytics** stopped taking new customers in 2025, so new projects should use Timestream for InfluxDB (or store time-series data in Aurora PostgreSQL, ClickHouse on EC2, or S3 Tables for analytics).

### Amazon OpenSearch Service

OpenSearch Service runs OpenSearch (the open-source fork of Elasticsearch) clusters, or **OpenSearch Serverless** collections that scale automatically. Use it for product and site search with relevance tuning, log and security analytics with OpenSearch Dashboards, and **vector search** for semantic search and RAG. It is also a common destination for logs streamed via Data Firehose. Tiered storage (UltraWarm and cold storage) keeps older log indices cheap.

### Choosing a database

| If you need... | Start with |
| --- | --- |
| A general-purpose relational database for a new app | Aurora PostgreSQL (or RDS PostgreSQL for small workloads) |
| Oracle, SQL Server or Db2 compatibility | RDS for that engine |
| Massive scale on known access patterns with no servers | DynamoDB |
| Multi-Region active-active SQL | Aurora DSQL |
| A cache or session store | ElastiCache for Valkey |
| Full-text or log search | OpenSearch Service |
| Relationships as the main query | Neptune |
| Analytics over large history | Redshift, or Athena on S3 |

The post "[Essential Database Internals Every Engineer Should Know](/blog/database-internals)" explains the storage engines (B-trees, LSM trees, WAL) behind many of these choices.

## Networking and content delivery

### Amazon VPC

A **Virtual Private Cloud** is your private network in a Region. Every EC2 instance, RDS database, ECS task and many other resources live in a VPC.

The building blocks:

- **CIDR block**: the VPC's IP range, for example `10.20.0.0/16`. Plan ranges so they don't overlap with other VPCs or your offices, or you won't be able to connect them later.
- **Subnets**: slices of the range, each in one AZ. A **public subnet** has a route to an **Internet Gateway**; a **private subnet** doesn't. Put load balancers in public subnets, and applications and databases in private subnets.
- **NAT Gateway**: lets instances in private subnets make outbound connections to the internet (package downloads, third-party APIs) without being reachable from it.
- **Route tables**: decide where traffic from each subnet goes.
- **Security groups**: stateful firewalls attached to network interfaces. Rules allow traffic (there are no deny rules) and can reference other security groups, so "the app tier can reach the database on 5432" is expressed without IP addresses.
- **Network ACLs**: stateless allow-and-deny rules at the subnet level. Most teams leave them open and rely on security groups.
- **VPC endpoints**: private connections to AWS services. **Gateway endpoints** for S3 and DynamoDB are free and keep that traffic off the NAT Gateway. **Interface endpoints** (powered by PrivateLink) exist for most other services.
- **VPC Flow Logs**: records of accepted and rejected connections, for troubleshooting and security analysis.

A classic three-tier layout across two or three AZs:

```
Internet
   │
Application Load Balancer        (public subnets, AZ a / b / c)
   │
ECS tasks or EC2 app servers     (private subnets, AZ a / b / c)
   │
Aurora writer + reader           (private "data" subnets, AZ a / b)
   │
NAT Gateway per AZ for outbound calls; S3 and DynamoDB via gateway endpoints
```

### Connecting networks

| Need | Service |
| --- | --- |
| Connect two VPCs | VPC peering (simple, non-transitive) |
| Connect many VPCs and on-premises networks in a hub and spoke | Transit Gateway |
| Expose one service privately to other VPCs or accounts without opening networks to each other | PrivateLink (endpoint services) |
| Service-to-service networking across VPCs and accounts with auth policies, without managing load balancers or meshes | VPC Lattice |
| A global WAN across Regions and offices, managed from one policy | Cloud WAN |
| An encrypted tunnel over the internet to your office | Site-to-Site VPN |
| A dedicated private line from your data centre | Direct Connect (1 to 400 Gbps) |
| Remote users into the VPC | Client VPN, or Verified Access for zero-trust access to internal apps without a VPN |

**VPC Lattice** is worth highlighting for microservices on AWS: it gives services stable names, routes HTTP, gRPC and TCP between them across VPCs and accounts, and enforces IAM-based auth policies, which removes much of the reason teams ran service meshes. **AWS App Mesh**, the managed Envoy mesh, was shut down on September 30, 2026; ECS Service Connect and VPC Lattice are its replacements.

### Elastic Load Balancing

| Load balancer | Layer | Use for |
| --- | --- | --- |
| Application Load Balancer (ALB) | 7 (HTTP/HTTPS, gRPC, WebSockets) | Web apps and APIs: path and host routing, TLS termination, authentication with Cognito or OIDC, routing to EC2, containers, IPs or Lambda |
| Network Load Balancer (NLB) | 4 (TCP, UDP, TLS) | Very high throughput, low latency, static IPs per AZ, non-HTTP protocols, PrivateLink endpoint services |
| Gateway Load Balancer (GWLB) | 3 | Inserting third-party firewalls and inspection appliances transparently |

The post "[Load Balancing Explained](/blog/load-balancing-explained)" covers the algorithms (round robin, least outstanding requests, consistent hashing) these use.

### Amazon Route 53

Route 53 is AWS's DNS service: domain registration, public and private hosted zones, and routing policies that turn DNS into a traffic-management tool:

- **Simple** and **weighted** (canary releases, gradual migrations: send 10% to the new stack).
- **Latency-based** (send users to the Region with the lowest latency for them).
- **Geolocation** and **geoproximity** (content by country, data-residency routing).
- **Failover** with **health checks** (active-passive DR).
- **Alias records**, which point a zone apex like `example.com` at a CloudFront distribution or load balancer at no query cost.

**Route 53 Resolver** handles DNS between your VPCs and on-premises networks, and **Resolver DNS Firewall** blocks queries to malicious domains. **Application Recovery Controller** adds routing controls for orchestrated multi-Region failover. For how DNS resolution works underneath, see "[How DNS Works](/blog/how-dns-works)".

### Amazon CloudFront

CloudFront is AWS's content delivery network, with hundreds of edge locations worldwide. It caches static content close to users, accelerates dynamic content over AWS's backbone, terminates TLS at the edge, and integrates with **AWS WAF** and **Shield** for protection.

Uses: serving websites and single-page apps from S3 (with **Origin Access Control** so the bucket stays private), video streaming, API acceleration, software downloads, and protecting origins from direct traffic. **CloudFront Functions** (lightweight JavaScript for header rewrites, redirects and simple auth, at very high scale) and **Lambda@Edge** (full Lambda for heavier logic) run code at the edge. Signed URLs and cookies restrict paid or private content. CloudFront also offers flat-rate pricing plans that bundle CDN, WAF, DDoS protection and DNS into a monthly price.

### AWS Global Accelerator

Global Accelerator gives you two static anycast IP addresses that route users onto AWS's network at the nearest edge and on to your load balancers or instances in one or more Regions, with failover in seconds. Use it for non-HTTP traffic (gaming over UDP, VoIP, IoT), when clients need fixed IPs on allow lists, or for fast multi-Region failover. For cacheable HTTP content, CloudFront is usually the better fit.

### Amazon API Gateway

API Gateway is a managed front door for APIs:

| Flavour | Use for |
| --- | --- |
| HTTP APIs | Most new REST-style APIs in front of Lambda or HTTP back ends: cheaper and faster, with JWT authorizers |
| REST APIs | When you need API keys and usage plans, request validation and transformation, caching, private APIs, or WAF integration on the API itself |
| WebSocket APIs | Real-time two-way apps: chat, live dashboards, multiplayer lobbies |

It handles throttling, authorisation (IAM, Cognito, Lambda authorizers, JWT), custom domains, stages and canary deployments. At re:Invent 2026 AWS added an **API Portal** for discovering APIs, including MCP and agent-to-agent endpoints.

## Application integration

Integration services let components talk asynchronously, which is how you build systems that tolerate failure and scale parts independently. The post "[Message Queues - A Field Guide to the Options Out There](/blog/message-queues-a-field-guide-to-the-options-out-there)" compares these with Kafka, RabbitMQ and others in more depth; here is the AWS view.

| Service | Model | Use for |
| --- | --- | --- |
| SQS | Queue (point-to-point) | Decoupling producers and workers, buffering load, background jobs |
| SNS | Pub/sub push | Fan-out of one message to many subscribers, plus SMS, email and mobile push |
| EventBridge | Event bus with content-based routing | Routing domain events and AWS or SaaS events to many targets by rules; scheduling |
| Step Functions | Workflow orchestration | Multi-step processes with retries, branching, waits and human approval |
| Kinesis Data Streams | Ordered, replayable stream | Real-time analytics, clickstreams, telemetry with multiple consumers |
| MSK | Managed Apache Kafka | Kafka workloads and ecosystem (Connect, Streams) |
| Amazon MQ | Managed ActiveMQ and RabbitMQ | Migrating apps that use JMS, AMQP, MQTT or STOMP |
| AppSync | Managed GraphQL and real-time pub/sub | GraphQL APIs over multiple data sources, live updates to clients |
| SES | Email sending and receiving | Transactional and marketing email |

### Amazon SQS

**Simple Queue Service** is a fully managed queue with practically unlimited throughput for standard queues. Producers send messages; consumers poll, process and delete them.

- **Standard queues**: at-least-once delivery, best-effort ordering, nearly unlimited throughput.
- **FIFO queues**: strict ordering within a **message group** and deduplication within a five-minute window. Throughput is 300 API calls per second per action without batching (3,000 messages with batches of ten), and far more in high-throughput mode.
- **Visibility timeout**: once a consumer receives a message, it is hidden for this period (up to 12 hours). If it isn't deleted in time, it reappears for another consumer. Set it longer than your processing time.
- **Dead-letter queues** catch messages that fail more than `maxReceiveCount` times, and **redrive** sends them back once fixed.
- **Long polling** (`WaitTimeSeconds` up to 20) cuts empty responses and cost.
- Messages can be up to 1 MiB (since 2025) and are retained for one minute to 14 days (four days by default).
- **Fair queues** (2025) reduce noisy-neighbour effects in multi-tenant standard queues, by keeping one tenant's backlog from delaying others.

Use SQS whenever one component produces work that another should process at its own pace: order processing, image resizing, sending emails, webhook delivery.

### Amazon SNS

**Simple Notification Service** pushes each published message to every subscription: SQS queues, Lambda functions, HTTP endpoints, email, SMS and mobile push. **Subscription filter policies** let each subscriber receive only the messages it cares about. The **SNS-to-SQS fan-out** pattern (publish once, deliver to a queue per consuming service) is a staple of AWS architectures. FIFO topics keep order when paired with FIFO queues.

### Amazon EventBridge

EventBridge is an event bus. Producers put JSON events; **rules** match them by content and route them to targets (Lambda, SQS, Step Functions, API destinations over HTTP, other buses, other accounts). It receives events from AWS services (an EC2 state change, an S3 object created, a CodePipeline failure) and from SaaS partners (Shopify, Zendesk, Datadog and others).

Related features:

- **EventBridge Scheduler**: one-off and recurring schedules (cron or rate) at large scale, for reminders, report generation and delayed actions, replacing cron servers.
- **Pipes**: point-to-point integrations from a source (SQS, Kinesis, DynamoDB Streams, MSK) through optional filtering and enrichment to a target, without glue code.
- **Schema registry** and **archive and replay** for events.

A rule that routes only high-value paid orders from the orders service to a fraud check looks like this:

```json
{
  "source": ["com.acme.orders"],
  "detail-type": ["OrderPaid"],
  "detail": {
    "currency": ["EUR", "USD"],
    "amount": [{ "numeric": [">=", 1000] }]
  }
}
```

**SNS vs EventBridge**: SNS is simpler and has higher throughput and lower latency for plain fan-out; EventBridge is better when many producers and consumers need rich content-based routing, cross-account buses, SaaS integration, schemas and replay.

### AWS Step Functions

Step Functions runs state machines defined in Amazon States Language (JSON), usually drawn in a visual editor. Each step can call Lambda or, directly, more than 200 AWS services (DynamoDB, SQS, ECS, Bedrock, Glue and so on), with built-in retries with backoff, catch blocks, parallel branches, maps over lists, and waits.

- **Standard workflows**: exactly-once step execution, run up to a year, full execution history. For order fulfilment, loan approval, ML pipelines, document processing with human review.
- **Express workflows**: at-least-once, up to five minutes, priced per request and duration, for high-volume, short-lived processing such as IoT ingestion or per-request orchestration.
- **Distributed Map** fans out across millions of S3 objects or items with high parallelism.

A minimal order workflow: charge the payment, and on failure release the reserved stock (a compensating action from the saga pattern):

```json
{
  "Comment": "Order fulfilment with compensation",
  "StartAt": "ReserveStock",
  "States": {
    "ReserveStock": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "reserve-stock", "Payload.$": "$" },
      "ResultPath": "$.reservation",
      "Next": "ChargePayment"
    },
    "ChargePayment": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "charge-payment", "Payload.$": "$" },
      "Retry": [{ "ErrorEquals": ["States.TaskFailed"], "MaxAttempts": 2, "BackoffRate": 2.0 }],
      "Catch": [{ "ErrorEquals": ["States.ALL"], "ResultPath": "$.error", "Next": "ReleaseStock" }],
      "End": true
    },
    "ReleaseStock": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "release-stock", "Payload.$": "$" },
      "Next": "OrderFailed"
    },
    "OrderFailed": { "Type": "Fail", "Error": "PaymentFailed" }
  }
}
```

**Step Functions vs Lambda durable functions**: Step Functions gives you a visual, declarative workflow with direct service integrations and per-step history, which suits processes that business stakeholders also need to read. Durable functions keep the workflow in ordinary code, which suits developers who prefer writing `await` over JSON.

### Streaming: Kinesis and MSK

- **Kinesis Data Streams** is an ordered, replayable log split into shards (or in on-demand mode, sized automatically). Records with the same partition key stay in order; retention runs from 24 hours to 365 days, and multiple consumers read independently. Use it for clickstreams, application events into analytics, IoT telemetry and change data capture.
- **Amazon Data Firehose** (formerly Kinesis Data Firehose) loads streaming data into S3, Redshift, OpenSearch, Splunk, Apache Iceberg tables and HTTP endpoints, with buffering, format conversion to Parquet and optional Lambda transformation, without code. It is the simplest way to land events in a data lake.
- **Amazon MSK** runs Apache Kafka: provisioned clusters (including **Express brokers** with faster scaling and higher throughput per broker), **MSK Serverless**, **MSK Connect** for Kafka Connect connectors, and **MSK Replicator** across clusters. Choose MSK when you want the Kafka protocol and ecosystem; see "[Apache Kafka Explained](/blog/how-apache-kafka-works)" for the internals.
- **Amazon Managed Service for Apache Flink** runs Flink applications for stateful stream processing: windowed aggregations, joins, real-time anomaly detection. (The older Kinesis Data Analytics for SQL was shut down in January 2026.)

### Amazon MQ, AppSync and SES

- **Amazon MQ** runs ActiveMQ and RabbitMQ brokers for applications that already use JMS, AMQP 0-9-1 or MQTT. It is for migration and compatibility; for new cloud-native work, SQS and SNS are simpler.
- **AWS AppSync** builds GraphQL APIs that resolve against DynamoDB, Aurora, Lambda, OpenSearch and HTTP sources, with real-time subscriptions over WebSockets. **AppSync Events** offers serverless WebSocket pub/sub channels without GraphQL.
- **Amazon SES** sends transactional email (receipts, password resets) and bulk email with DKIM, SPF and DMARC support, dedicated IPs, deliverability dashboards and inbound email processing. **AWS End User Messaging** covers SMS, voice and push, taking over from **Pinpoint**, which was shut down in October 2026.

## Analytics

AWS's analytics services are built around the **data lake on S3**: raw and processed data stored cheaply in open formats (Parquet, Apache Iceberg), catalogued centrally, and queried by whichever engine suits the job.

| Service | Role | Use for |
| --- | --- | --- |
| S3 and S3 Tables | Storage | The data lake itself, with Iceberg tables managed by S3 |
| AWS Glue | Catalog, ETL, crawlers, data quality | The metadata catalog every engine shares; serverless Spark ETL jobs |
| Lake Formation | Fine-grained access control | Table-, column- and row-level permissions across engines |
| Athena | Serverless SQL on S3 | Ad hoc queries, log analysis, lightweight BI, paying per data scanned |
| Redshift | Data warehouse | Fast, concurrent SQL for dashboards and reporting at scale |
| EMR | Managed Spark, Hive, Presto/Trino, Flink | Large or custom big-data processing on EC2, EKS or serverless |
| Data Firehose, Kinesis, MSK, Managed Flink | Streaming ingestion and processing | Real-time data into the lake and real-time analytics |
| Amazon Quick Suite (including Quick Sight) | BI and AI-assisted analysis | Dashboards, natural-language questions, embedded analytics |
| SageMaker Unified Studio and SageMaker Catalog | Unified data and AI workspace, governance | One place for data engineers, analysts and ML teams to find and use governed data |
| Clean Rooms | Privacy-preserving collaboration | Joint analysis with partners without sharing raw data (advertising, healthcare) |
| Entity Resolution | Record matching | Linking customer records across systems |

### AWS Glue and Lake Formation

**Glue** has several parts: the **Data Catalog** (a Hive-compatible metastore that Athena, Redshift Spectrum, EMR and others share), **crawlers** that infer schemas from S3 data, serverless **Spark and Python ETL jobs**, **Glue Data Quality** rules, and **zero-ETL** integrations that replicate SaaS and database sources into the lake or Redshift. At re:Invent 2026 the catalog gained semantic search and discovery of third-party catalogs (Snowflake Horizon, Databricks Unity Catalog).

**Lake Formation** sits on top of the catalog and lets you grant "analysts in the EU can read these columns of the `orders` table, only rows where `region = 'EU'`" once, enforced across Athena, Redshift, EMR and Glue.

### Amazon Athena

Athena runs SQL directly over files in S3 with no infrastructure, billing per terabyte scanned (or by provisioned capacity). It is the quickest way to answer questions about CloudTrail logs, ALB logs, VPC Flow Logs or exported data. **Federated queries** reach DynamoDB, RDS and other sources, and Athena also runs Spark notebooks. At re:Invent 2026 AWS previewed an **Athena engine powered by DuckDB**, and announced plans to make DuckDB SQL a common dialect across its analytics services.

The cost and speed of Athena depend almost entirely on how much data each query scans. Store data as Parquet or Iceberg (not CSV or JSON), partition by the columns you filter on (usually date), and compact small files.

```sql
-- Top 10 client IPs by 5xx errors on the checkout ALB yesterday.
-- Partitioned by day, so only one day's logs are scanned.
SELECT client_ip, count(*) AS errors
FROM alb_logs
WHERE day = '2026/12/19'
  AND request_url LIKE '%/checkout%'
  AND elb_status_code >= 500
GROUP BY client_ip
ORDER BY errors DESC
LIMIT 10;
```

### Amazon Redshift

Redshift is a columnar, massively parallel data warehouse. **Redshift Serverless** scales compute automatically and bills per second of use; provisioned **RA3** clusters separate compute from managed storage on S3. Features include **Spectrum** (query S3 data directly), **data sharing** across clusters and accounts without copying, **zero-ETL** from Aurora, RDS and DynamoDB, materialized views, concurrency scaling for dashboard peaks, and Redshift ML.

**Athena vs Redshift**: Athena is serverless and excellent for intermittent, exploratory queries; Redshift wins for many concurrent users, complex joins over large fact tables, and predictable sub-second dashboard performance. Many teams use both on the same lake.

### Amazon EMR

EMR runs open-source frameworks (Spark, Hive, Trino, HBase, Flink) on EC2 clusters, on EKS, or as **EMR Serverless**. Choose it for large Spark workloads, custom libraries, fine control of the cluster, or cost control with Spot instances. For straightforward ETL, Glue jobs require less setup.

### Business intelligence: Quick Suite

**Amazon Quick Suite** (generally available since October 2025) combines BI dashboards (the product formerly called QuickSight, now Quick Sight), natural-language research and question answering across business data, and automations that can act in tools such as Jira and ServiceNow. Use it for dashboards embedded in your SaaS product, self-service analytics, and AI assistants grounded in company data. It is also the direction AWS points to for enterprise assistants now that **Amazon Q Business** is closed to new customers.

## Machine learning and generative AI

AWS's AI offering has three layers: infrastructure (chips and instances), platforms for building (SageMaker AI, Bedrock, AgentCore), and ready-made applications (Quick Suite, Kiro, Amazon Connect, and task-specific AI services).

### Amazon Bedrock

Bedrock gives API access to foundation models from many providers through one service, inside your AWS account's security boundary: Anthropic Claude, Amazon Nova, Meta Llama, Mistral, Cohere, AI21, DeepSeek, Qwen, OpenAI's open-weight models and others, with the exact list varying by Region. Your prompts and outputs aren't used to train the base models, and traffic can stay private via PrivateLink.

Around the models, Bedrock provides:

- **Knowledge Bases**: managed retrieval-augmented generation. Point it at S3, Confluence, SharePoint, Salesforce or web crawls, and it chunks, embeds and stores vectors (in OpenSearch Serverless, S3 Vectors, Aurora PostgreSQL, Neptune Analytics or others), then retrieves context for prompts.
- **Guardrails**: content filters, denied topics, PII redaction, prompt-attack detection and **automated reasoning checks** that verify answers against formal policy rules.
- **Model customisation**: fine-tuning, continued pre-training and distillation for supported models.
- **Batch inference** at a discount, **cross-Region inference** profiles for higher throughput, **prompt caching**, and **provisioned throughput** for guaranteed capacity.
- **Evaluations** to compare models and RAG setups on your data.

Bedrock's original agents feature (now called **Bedrock Agents Classic**) stopped taking new customers in mid-2026; new agent work goes on AgentCore. At re:Invent 2026 AWS previewed **Bedrock Gateway** (central model access, spend limits and monitoring across Bedrock and external providers) and **smart routing** that picks a model per request.

A minimal call with the Converse API, which uses the same request shape for every model:

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")


def summarise_ticket(ticket_text: str, model_id: str) -> str:
    """Summarise a support ticket in two sentences with any Converse-capable model."""
    response = bedrock.converse(
        modelId=model_id,  # a model ID or inference profile enabled in your account
        system=[{"text": "You summarise customer support tickets for agents."}],
        messages=[{"role": "user", "content": [{"text": ticket_text}]}],
        inferenceConfig={"maxTokens": 300, "temperature": 0.2},
    )
    return response["output"]["message"]["content"][0]["text"]
```

### Amazon Bedrock AgentCore

AgentCore (generally available since October 2025) is infrastructure for running AI agents in production, with any framework (Strands Agents, LangGraph, CrewAI and others) and any model:

- **Runtime**: serverless, session-isolated hosting for agents, with long-running sessions.
- **Memory**: short-term and long-term memory, including episodic memory.
- **Gateway**: turns existing APIs and Lambda functions into tools agents can call over the Model Context Protocol (MCP).
- **Identity**: lets agents act on behalf of users with OAuth and API keys to third-party services.
- **Code Interpreter** and **Browser**: sandboxed tools for running code and browsing websites.
- **Observability**, **Evaluations** and **Policy** for tracing, quality checks and controlling what agents may do.

AWS's 2026 security announcements build on this: **IAM agent workload identity** (preview) gives each agent its own verifiable identity, and **AWS Greenlight** (preview) uses automated reasoning to keep agents within business rules.

### Amazon SageMaker AI

**SageMaker AI** (renamed from SageMaker in late 2024) is the platform for building, training and deploying your own ML models: notebooks and **SageMaker Studio**, managed training jobs (including distributed training and Spot), **HyperPod** for resilient large-scale training and inference clusters, **JumpStart** for open models, **Pipelines** for MLOps, a model registry, and real-time, serverless, asynchronous and batch inference endpoints. Use it when you train or fine-tune models yourself (fraud scoring, demand forecasting, recommendation, computer vision) or host open-weight models with full control.

The broader **Amazon SageMaker** brand now also covers **SageMaker Unified Studio**, a workspace that brings analytics (EMR, Glue, Athena, Redshift) and AI (SageMaker AI, Bedrock) together over shared, governed data.

Several older SageMaker features (Clarify, Debugger, Model Monitor, Ground Truth, Studio Lab and others) entered maintenance in 2026, so check the current status of a sub-feature before building on it.

### Task-specific AI services

These are pre-trained APIs: you send data and get results, with no ML expertise needed.

| Service | What it does | Typical use |
| --- | --- | --- |
| Rekognition | Image and video analysis: labels, faces, text, unsafe content | Content moderation, identity verification, media search |
| Textract | Text, forms, tables and signatures from documents | Invoice and claims processing, KYC documents |
| Transcribe | Speech to text, with call analytics | Call-centre analytics, subtitles, meeting notes |
| Polly | Text to speech | Voice interfaces, accessibility, audio articles |
| Translate | Machine translation | Localising content, multilingual support |
| Comprehend | Entities, sentiment, PII detection, classification | Routing tickets, redacting PII, analysing reviews |
| Personalize | Recommendations from your interaction data | "Customers also bought", personalised feeds |
| Lex | Conversational interfaces (voice and chat bots) | IVR and chatbots, especially with Amazon Connect |
| Bedrock Data Automation | Multimodal extraction from documents, images, audio and video using generative AI | Turning unstructured content into structured data for workflows |

Many problems these services addressed individually (classification, extraction, summarisation) can now also be done with a foundation model via Bedrock. The task-specific services are still cheaper, faster and more predictable for high-volume, narrow jobs.

**Retired or closed to new customers**: Amazon Kendra (enterprise search) and Amazon Q Business are in maintenance; Lookout for Vision, Lookout for Metrics and Lookout for Equipment have been shut down; Amazon Forecast and Fraud Detector are in maintenance. Use Bedrock Knowledge Bases or OpenSearch for search, Quick Suite for enterprise assistants, and SageMaker AI or foundation models for forecasting and anomaly detection.

### AI for builders: Kiro and Amazon Q Developer

**Kiro** (generally available since November 2025) is AWS's agentic IDE and CLI, built around **spec-driven development**: it turns a prompt into requirements, a design and a task list before writing code. The **Amazon Q Developer IDE plugins** are in sunset (end of support April 30, 2027), and AWS recommends Kiro instead. AWS also offers **AWS Transform** for agentic modernisation of mainframe, VMware, .NET and Java codebases, and **AWS Ops Agent** (formerly DevOps Agent) for investigating operational incidents.

### AI infrastructure

- **GPU instances**: P5 and P6 (NVIDIA H100, H200, B200, GB200 and GB300), and at re:Invent 2026 P7 instances and UltraServers on NVIDIA Vera Rubin; G-family instances for inference and graphics.
- **AWS Trainium** chips (Trn2, Trn3 UltraServers) for training and inference at lower cost per token, and **Inferentia** (Inf2) for inference. They use the **Neuron SDK** with PyTorch and JAX.
- **Capacity Blocks for ML** reserve GPU or Trainium capacity for a fixed window, which suits planned training runs.

## Security, identity and compliance

Security on AWS is mostly configuration: getting identities, permissions, network boundaries, encryption and detection right. The services below cover each layer.

### Identity and access

**AWS IAM** controls who can do what to which resources. Its core concepts:

- **Principals**: IAM users (avoid for humans), **roles** (assumed by people, services, EC2 instances, Lambda functions, other accounts) and federated identities.
- **Policies**: JSON documents with `Effect`, `Action`, `Resource` and optional `Condition`. Identity-based policies attach to principals; **resource-based policies** attach to resources like S3 buckets, KMS keys and SQS queues.
- **Evaluation logic**: everything is denied by default; an explicit `Allow` grants; an explicit `Deny` anywhere wins.
- **Guardrails above IAM**: **service control policies (SCPs)** and **resource control policies (RCPs)** in Organizations set the maximum permissions for whole accounts, and **permission boundaries** cap what a role can be granted.

A least-privilege policy for an invoice service that can only read and write its own prefix and use one KMS key:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "InvoiceObjects",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::acme-invoices-prod/customers/*"
    },
    {
      "Sid": "ListOnlyCustomerPrefix",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::acme-invoices-prod",
      "Condition": { "StringLike": { "s3:prefix": ["customers/*"] } }
    },
    {
      "Sid": "UseInvoiceKey",
      "Effect": "Allow",
      "Action": ["kms:Decrypt", "kms:GenerateDataKey"],
      "Resource": "arn:aws:kms:eu-central-1:111122223333:key/0a1b2c3d-1111-2222-3333-444455556666"
    }
  ]
}
```

Rules of thumb:

- Humans sign in through **IAM Identity Center** (single sign-on with your identity provider, short-lived credentials, permission sets across accounts), not IAM users with access keys.
- Workloads use **roles**: instance profiles for EC2, task roles for ECS, execution roles for Lambda, **EKS Pod Identity** for Kubernetes pods, and **IAM Roles Anywhere** for servers outside AWS. No long-lived keys in code or environment variables.
- Use **IAM Access Analyzer** to find resources shared outside your organisation, unused permissions, and to generate least-privilege policies from CloudTrail activity.
- Protect the root user with MFA (now enforced) and don't use it day to day.

Other identity services:

- **Amazon Cognito**: sign-up, sign-in and user directories for your application's customers, with social and enterprise federation, MFA, passkeys and managed login pages. It issues JWTs your APIs can verify.
- **Amazon Verified Permissions**: fine-grained authorisation for your own application using the Cedar policy language ("a doctor can view records of patients in their department"), instead of hard-coding rules.
- **AWS Directory Service**: managed Microsoft Active Directory for Windows workloads.

### Data protection

- **AWS KMS**: create and control encryption keys. Most services encrypt at rest with KMS keys; customer-managed keys give you key policies, rotation and an audit trail of every use. **CloudHSM** provides dedicated HSMs for strict compliance.
- **Secrets Manager**: store and automatically rotate database passwords, API keys and tokens. **Systems Manager Parameter Store** is the cheaper option for configuration and simple secrets.
- **AWS Certificate Manager (ACM)**: free public TLS certificates with automatic renewal for load balancers, CloudFront and API Gateway; **Private CA** for internal certificates.
- **Amazon Macie**: discovers sensitive data (PII, credentials, financial data) in S3 and reports buckets that are public or unencrypted.

### Network and application protection

- **AWS WAF**: web application firewall rules on CloudFront, ALB, API Gateway, AppSync and Cognito. Managed rule groups cover OWASP-style attacks, known bad inputs, IP reputation and bot control; rate-based rules limit abusive clients. (The post "[OWASP Top 10 2025 Explained](/blog/owasp-top-10-explained)" describes the attacks these rules target.) WAF Classic was shut down in October 2026.
- **AWS Shield**: **Standard** DDoS protection is automatic and free; **Advanced** adds protection for larger attacks, a response team and cost protection.
- **AWS Network Firewall**: managed, stateful network inspection and intrusion prevention for VPC traffic, including domain filtering for egress.
- **Firewall Manager**: applies WAF, Shield, security group and Network Firewall policies across all accounts in an organisation.

### Detection and response

| Service | What it does |
| --- | --- |
| CloudTrail | Records every API call in your accounts: who did what, when, from where. Turn on an organisation trail to a locked-down log archive account |
| GuardDuty | Threat detection from CloudTrail, VPC Flow Logs, DNS logs, EKS and runtime telemetry: crypto-mining, compromised credentials, unusual API calls, malware in S3 and EBS |
| Inspector | Continuous vulnerability scanning of EC2, container images in ECR and Lambda functions, plus code scanning |
| Security Hub | Aggregates and correlates findings from GuardDuty, Inspector, Macie and partners, runs security best-practice checks, and prioritises exposures |
| Detective | Investigates findings with graphs of related activity |
| Security Lake | Centralises security logs in OCSF format in your own S3 data lake |
| AWS Config | Records resource configuration over time and evaluates compliance rules (for example "all EBS volumes encrypted") |

### Governance and compliance

- **AWS Organizations**, **Control Tower** (landing zone with preventive and detective controls) and **Service Catalog** (approved, pre-configured products teams can launch themselves).
- **AWS Artifact** provides AWS's compliance reports (SOC, ISO, PCI) and agreements such as HIPAA BAAs.
- **AWS Assurance** (announced generally available at re:Invent 2026) automates compliance monitoring against more than 15 frameworks; **Audit Manager**, the older service, is now in maintenance.

## Management, observability and cost

### Observability: CloudWatch and X-Ray

**Amazon CloudWatch** is the default monitoring service:

- **Metrics**: every AWS service publishes metrics automatically (CPU, latency, queue depth, throttles). Publish custom metrics from your apps, or log them in **Embedded Metric Format**.
- **Logs**: collect application and service logs; query them with **Logs Insights**; set retention so you don't keep debug logs forever; route to S3 for archiving.
- **Alarms**: thresholds or anomaly detection on metrics, notifying SNS or triggering auto scaling and automated actions. **Composite alarms** reduce noise.
- **Dashboards**, **Synthetics** canaries (scripted checks of your endpoints and user journeys) and **RUM** (real user monitoring from browsers).
- **Application Signals**: automatic service-level dashboards, SLOs and service maps from OpenTelemetry instrumentation.
- **Container Insights** and **Lambda Insights** for container and function metrics.

**AWS X-Ray** and CloudWatch's OpenTelemetry-based tracing follow a request across services to find where latency comes from. **Amazon Managed Service for Prometheus** and **Amazon Managed Grafana** run those open-source tools for teams already using them, especially on EKS.

### Infrastructure as code

| Tool | What it is | Choose when |
| --- | --- | --- |
| CloudFormation | AWS's native IaC: YAML or JSON templates deployed as stacks, with drift detection, change sets and StackSets across accounts | You want AWS-native, declarative templates with day-one support for new services |
| AWS CDK | Define infrastructure in TypeScript, Python, Java, C# or Go; it synthesises CloudFormation | Developers want loops, types, reusable constructs and sensible defaults |
| AWS SAM | A CloudFormation extension and CLI for serverless apps, with local testing | Lambda, API Gateway and Step Functions-centric apps |
| Terraform / OpenTofu | Third-party, multi-cloud IaC | Multi-cloud estates or teams already standardised on HCL |

A CDK stack that wires an SQS queue with a dead-letter queue to a Lambda consumer, with partial batch responses turned on:

```typescript
import { App, Duration, Stack, StackProps } from "aws-cdk-lib";
import * as lambda from "aws-cdk-lib/aws-lambda";
import * as sqs from "aws-cdk-lib/aws-sqs";
import { SqsEventSource } from "aws-cdk-lib/aws-lambda-event-sources";
import { Construct } from "constructs";

class OrderProcessingStack extends Stack {
  constructor(scope: Construct, id: string, props?: StackProps) {
    super(scope, id, props);

    const deadLetters = new sqs.Queue(this, "OrderEventsDlq", {
      retentionPeriod: Duration.days(14),
    });

    const orderEvents = new sqs.Queue(this, "OrderEvents", {
      visibilityTimeout: Duration.seconds(180), // > 6x the function timeout
      deadLetterQueue: { queue: deadLetters, maxReceiveCount: 5 },
    });

    const processor = new lambda.Function(this, "OrderProcessor", {
      runtime: lambda.Runtime.PYTHON_3_13,
      architecture: lambda.Architecture.ARM_64, // Graviton: cheaper per GB-second
      handler: "handler.handler",
      code: lambda.Code.fromAsset("functions/order_processor"),
      memorySize: 512,
      timeout: Duration.seconds(30),
    });

    processor.addEventSource(new SqsEventSource(orderEvents, {
      batchSize: 10,
      reportBatchItemFailures: true,
    }));
  }
}

const app = new App();
new OrderProcessingStack(app, "OrderProcessingStack", {
  env: { region: "eu-central-1" },
});
```

AWS recommends setting an SQS queue's visibility timeout to at least six times the function timeout when Lambda consumes it, which is why the queue above uses 180 seconds for a 30-second function.

### Operations

- **AWS Systems Manager**: Session Manager (shell access without SSH), Patch Manager, Run Command, State Manager, Parameter Store, Automation runbooks and inventory across EC2 and on-premises servers.
- **AWS Health** reports service events and scheduled maintenance that affect your resources.
- **Trusted Advisor** checks for cost, security, performance and fault-tolerance issues.
- **Resilience Hub** and **Fault Injection Service** assess and test resilience: FIS runs controlled chaos experiments such as terminating instances, injecting latency or simulating an AZ power interruption.
- **Elastic Disaster Recovery** continuously replicates servers to AWS for low-cost DR with recovery in minutes.

### Cost management

- **Cost Explorer** and the **Cost and Usage Report (CUR 2.0)** / **Data Exports** show where money goes; tag resources (`team`, `service`, `env`) and activate cost allocation tags so you can split the bill.
- **AWS Budgets** alerts on actual or forecast spend, and **Cost Anomaly Detection** flags unusual jumps.
- **Compute Optimizer** recommends right-sizing for EC2, EBS, Lambda, ECS and RDS, and **Cost Optimization Hub** gathers savings opportunities.
- **Savings Plans** and **Reserved Instances** for the steady baseline.

## Developer tools

| Service | Purpose |
| --- | --- |
| CodeBuild | Managed build and test runners, billed per minute; also usable as self-hosted GitHub Actions runners |
| CodePipeline | Release pipelines across source, build, test and deploy stages |
| CodeDeploy | Rolling, blue/green and canary deployments to EC2, ECS and Lambda, with automatic rollback on alarms |
| CodeCommit | Managed Git repositories. Closed to new customers in 2024, then made available again in late 2025; most teams use GitHub, GitLab or Bitbucket with CodeConnections |
| CodeArtifact | Private package repository for Maven, npm, PyPI, NuGet and others, proxying public registries |
| CloudShell | A browser-based shell with the AWS CLI pre-authenticated |
| Amplify | Hosting and back end for web and mobile front ends; reintroduced at re:Invent 2026 as a bundled platform with hosting, PostgreSQL, auth and a generated data API |
| Device Farm | Testing mobile and web apps on real devices |

Cloud9 and CodeCatalyst are closed to new customers, CodeStar was shut down in 2024, and Infrastructure Composer reached end of support in December 2026. Local IDEs with the AWS Toolkit, Kiro, or GitHub-based workflows are the usual replacements.

## Migration and hybrid

- **AWS Application Migration Service (MGN)**: rehost (lift and shift) servers by continuous block-level replication, then cut over with minimal downtime.
- **AWS Database Migration Service (DMS)**: migrate databases with ongoing replication, including between engines (Oracle to Aurora PostgreSQL), with **Schema Conversion** for the schema and code. DMS is also handy for change data capture into S3 or Kinesis.
- **AWS Transform**: agentic AI that analyses and modernises mainframe, VMware, .NET and Java estates.
- **Migration Evaluator** builds a business case from your current inventory. (Migration Hub entered maintenance in late 2025; AWS Transform now covers much of its planning role.)
- **Hybrid**: Outposts, EKS Anywhere and EKS Hybrid Nodes, ECS Anywhere, Systems Manager for on-premises servers, Storage Gateway and Direct Connect.

## Specialist and industry services

A brief tour of the rest, so you know they exist:

- **End-user computing**: **WorkSpaces** (virtual desktops), **WorkSpaces Applications** (formerly AppStream 2.0, for streaming desktop apps to a browser). WorkMail and WorkSpaces Thin Client are in sunset.
- **Customer engagement**: **Amazon Connect** is a cloud contact centre with AI agents, voice, chat, case management and analytics, billed per use.
- **IoT**: **IoT Core** (secure MQTT connectivity and rules for millions of devices), **Greengrass** v2 (edge runtime), **IoT Device Management**, **IoT SiteWise** for industrial equipment data, and **FreeRTOS** for microcontrollers. IoT Analytics, IoT Events and Greengrass v1 have been shut down.
- **Media**: **AWS Elemental MediaConvert** (file-based transcoding, replacing the retired Elastic Transcoder), **MediaLive** and **MediaPackage** for live video, **Interactive Video Service (IVS)** for low-latency live streaming in apps, and **Deadline Cloud** for render farms.
- **Games**: **GameLift** for dedicated game server hosting and matchmaking.
- **Location**: **Amazon Location Service** for maps, geocoding, routing and geofencing.
- **Space and science**: **Ground Station** for satellite communication, **Braket** for quantum computing, **HealthOmics** and **HealthLake** for genomics and FHIR health data.
- **Supply chain, finance and industry**: AWS Supply Chain, AWS B2B Data Interchange (EDI), Amazon Managed Blockchain (now in sunset).
- **Marketplace and billing**: **AWS Marketplace** for buying third-party software billed through AWS, and **AWS Payments Manager** (2026) for invoice reconciliation.

## Services to avoid for new work

AWS publishes a product lifecycle page that sorts retiring services into three stages: **maintenance** (no new customers, existing ones keep running, no new features), **sunset** (an end-of-support date is set; migrate) and **full shutdown**. Here are the ones most likely to show up in older tutorials, with what to use instead.

| Service | Status (December 2026) | Use instead |
| --- | --- | --- |
| AWS App Runner | Maintenance (no new customers since April 30, 2026) | ECS Express Mode, ECS on Fargate |
| AWS App Mesh | Shut down September 30, 2026 | ECS Service Connect, VPC Lattice, Istio on EKS |
| Amazon Pinpoint | Shut down October 30, 2026 | AWS End User Messaging, Amazon Connect, SES |
| Amazon QLDB | Shut down July 31, 2025 | Aurora PostgreSQL with audit tables, DynamoDB with streams |
| Amazon Kendra | Maintenance | Bedrock Knowledge Bases, OpenSearch Service |
| Amazon Q Business | Maintenance | Amazon Quick Suite |
| Amazon Q Developer IDE plugins | Sunset, end of support April 30, 2027 | Kiro |
| Bedrock Agents Classic | Maintenance | Bedrock AgentCore |
| Timestream for LiveAnalytics | Maintenance | Timestream for InfluxDB |
| Kinesis Data Analytics for SQL | Shut down January 27, 2026 | Managed Service for Apache Flink |
| Elastic Transcoder | Shut down November 13, 2025 | AWS Elemental MediaConvert |
| Snowball Edge, Snowmobile | Shut down | DataSync, Direct Connect, Data Transfer Terminal |
| AWS Proton | Shut down October 7, 2026 | CDK, Service Catalog, internal developer platforms |
| Cloud9, CodeCatalyst | Maintenance | Local IDE with AWS Toolkit, Kiro, GitHub |
| CodeStar, OpsWorks | Shut down 2024 | CodePipeline, Systems Manager, CDK |
| S3 Select, S3 Object Lambda | Maintenance | Athena, or Lambda in front of S3 |
| CloudSearch | Maintenance | OpenSearch Service |
| Amazon Forecast, Fraud Detector | Maintenance | SageMaker AI, foundation models via Bedrock |
| Lookout for Vision / Metrics / Equipment | Shut down | SageMaker AI, Rekognition Custom Labels |
| IoT Analytics, IoT Events | Shut down | IoT Core rules, Kinesis, Managed Flink, Lambda |
| AWS WAF Classic | Shut down October 7, 2026 | AWS WAF (current version) |
| Audit Manager, CloudTrail Lake | Maintenance | AWS Assurance; CloudTrail with Athena or Security Lake |
| Amazon WorkDocs | Shut down April 25, 2025 | S3, third-party document platforms |
| Amazon Chime | Shut down February 20, 2026 | Other meeting tools; Chime SDK for developers (partly retiring) |
| Amazon Mechanical Turk | Shut down September 29, 2026 | Third-party crowdsourcing platforms |

Check the [AWS product lifecycle page](https://aws.amazon.com/products/lifecycle) before adopting any service you haven't used recently: AWS announces a new batch roughly every quarter.

## Putting it together: reference architectures

Services make more sense in combination. Here are six common shapes.

### 1. A classic containerised web application

```
Route 53 ──► CloudFront (+ WAF) ──► ALB ──► ECS on Fargate (2-3 AZs)
                  │                              │
                  └── S3 (static assets)         ├──► Aurora PostgreSQL (Multi-AZ, RDS Proxy)
                                                 ├──► ElastiCache for Valkey (sessions, cache)
                                                 └──► SQS ──► worker tasks (emails, PDFs)
Secrets Manager for credentials · CloudWatch + X-Ray · CodePipeline + CodeBuild · ECR
```

This is the default for most business applications: a SaaS product, an internal portal, an e-commerce back end. Every tier spans AZs, the database fails over automatically, slow work goes through a queue, and nothing has a public IP except the load balancer.

### 2. A serverless API

```
Client ──► API Gateway (HTTP API, JWT auth via Cognito) ──► Lambda ──► DynamoDB
                                                              │
                                    S3 uploads via presigned URLs ──► Lambda (process)
                                    EventBridge Scheduler ──► Lambda (nightly jobs)
```

Good for start-ups, mobile back ends and products with unpredictable traffic: it costs almost nothing at low volume and scales without capacity planning. The trade-offs are cold starts, the 15-minute limit and the need to model DynamoDB access patterns carefully.

### 3. An event-driven order pipeline

```
Checkout service ──► EventBridge bus "orders"
                        ├── rule: OrderPlaced ──► Step Functions (reserve stock → charge → ship)
                        ├── rule: OrderPaid, amount ≥ 1000 ──► SQS ──► fraud-check service
                        ├── rule: all events ──► Data Firehose ──► S3 data lake (Iceberg)
                        └── rule: OrderShipped ──► SNS ──► SES email + mobile push
```

Each consumer is independent and can fail, retry or be redeployed without touching checkout. This is the shape described in "[Microservices vs Monolithic Architecture](/blog/microservices-vs-monolithic-architecture)" and "[Domain-Driven Design Explained with Real-World Java Examples](/blog/domain-driven-design)", built from managed parts.

### 4. A data lake and analytics platform

```
Sources: Aurora (zero-ETL), SaaS apps (Glue zero-ETL / AppFlow), events (Kinesis / Firehose), files (Transfer Family)
   ──► S3 raw zone ──► Glue / EMR jobs ──► S3 curated zone (Iceberg / S3 Tables)
   ──► Glue Data Catalog + Lake Formation permissions
   ──► Athena (ad hoc) · Redshift Serverless (BI) · SageMaker AI (ML) · Quick Suite (dashboards)
```

### 5. A retrieval-augmented generation (RAG) assistant

```
Documents in S3 / Confluence / SharePoint ──► Bedrock Knowledge Base
      (chunk → embed → store in S3 Vectors or OpenSearch Serverless)
User ──► CloudFront ──► API Gateway ──► Lambda or AgentCore Runtime
      ──► retrieve context ──► Bedrock model (Converse API) with Guardrails ──► answer with citations
Conversation state in DynamoDB or AgentCore Memory · traces in CloudWatch
```

Use it for internal knowledge assistants, support bots and document Q&A. The quality depends mostly on chunking, metadata filtering, and evaluating answers against a test set, not on the model alone.

### 6. A multi-account landing zone

```
Management account (Organizations, billing, SCPs)
 ├── Security OU: security tooling account (GuardDuty, Security Hub admin), log archive account (CloudTrail, Config)
 ├── Infrastructure OU: shared network account (Transit Gateway or Cloud WAN, egress, DNS)
 ├── Workloads OU: dev / staging / prod accounts per product
 └── Sandbox OU: experiments with budgets and tight SCPs
People sign in through IAM Identity Center; Control Tower applies the guardrails.
```

Set this up before the number of teams and workloads grows, because moving resources between accounts later is painful.

## Cost traps and how to avoid them

| Trap | Why it hurts | Fix |
| --- | --- | --- |
| NAT Gateway data processing | Charged per GB on top of hourly fees; container image pulls and S3 traffic through NAT add up | Gateway endpoints for S3 and DynamoDB, interface endpoints for ECR and other heavy services, ECR pull-through cache |
| Cross-AZ and cross-Region traffic | Per-GB charges between AZs and Regions, often from chatty microservices or replicas | Keep chatty components AZ-aware, compress, cache, and check data transfer in Cost Explorer |
| Internet egress | Data out to the internet is the most expensive transfer | Serve through CloudFront, which also has flat-rate plans |
| Idle and forgotten resources | Unattached EBS volumes, old snapshots, idle load balancers, dev clusters running nights and weekends | Tagging, Budgets, schedules, Trusted Advisor and Compute Optimizer |
| CloudWatch Logs | Ingesting verbose logs and keeping them forever | Set retention, sample debug logs, use the Infrequent Access log class, archive to S3 |
| Public IPv4 addresses | Every public IPv4 address is billed per hour (since February 2024) | Private subnets behind load balancers, IPv6 where possible |
| Over-provisioning | Instances and databases sized for peaks that never come | Auto scaling, serverless options, Graviton, right-sizing recommendations |
| No commitment discounts | Paying on-demand for a steady baseline | Compute Savings Plans for the floor of your usage |
| DynamoDB scans and S3 request storms | Per-request pricing punishes inefficient access | Model access patterns; batch small objects |

## Decision cheat sheet

| I need to... | Reach for |
| --- | --- |
| Run a containerised web service with minimal setup | ECS Express Mode |
| Run containers with full control but no servers | ECS on Fargate |
| Run Kubernetes | EKS (with Auto Mode) |
| Run code in response to events | Lambda |
| Run a virtual machine | EC2 (Graviton first) |
| Run thousands of batch jobs | AWS Batch |
| Host a simple website or small app at a flat price | Lightsail, or S3 + CloudFront for static sites |
| Store files, backups or a data lake | S3 (with lifecycle rules) |
| Give a VM a disk | EBS gp3 |
| Share a file system between servers | EFS (Linux), FSx for Windows (SMB) |
| A relational database | Aurora PostgreSQL or RDS |
| Key-value at any scale | DynamoDB |
| A cache | ElastiCache for Valkey |
| Search | OpenSearch Service |
| Decouple two services | SQS |
| Fan out one event to many consumers | SNS or EventBridge |
| Orchestrate a multi-step process | Step Functions or Lambda durable functions |
| Stream events in order with replay | Kinesis Data Streams or MSK |
| Query logs or files with SQL | Athena |
| Run a data warehouse | Redshift Serverless |
| Call foundation models | Bedrock |
| Run agents in production | Bedrock AgentCore |
| Train my own models | SageMaker AI |
| Extract text from documents | Textract or Bedrock Data Automation |
| Put a CDN in front of my site | CloudFront |
| Route users by latency or fail over between Regions | Route 53 |
| Authenticate my app's users | Cognito |
| Sign in my employees | IAM Identity Center |
| Store secrets | Secrets Manager |
| Detect threats | GuardDuty + Security Hub |
| Monitor everything | CloudWatch (+ X-Ray / Application Signals) |
| Define infrastructure as code | CDK or CloudFormation (or Terraform) |
| Migrate servers / databases | MGN / DMS |

## What changed recently

AWS ships thousands of updates a year. The ones that most change the advice in a guide like this, from re:Invent 2025 through re:Invent 2026:

- **Serverless grew up**: Lambda durable functions and Lambda Managed Instances (2025), ECS Express Mode replacing App Runner as the easy container path, and EKS Auto Mode for hands-off Kubernetes.
- **S3 became a database-like platform**: S3 Tables for Iceberg, S3 Vectors for embeddings, S3 Metadata, 50 TB objects, and conditional writes.
- **Agents everywhere**: AgentCore became the production platform for agents, with IAM agent identities, Greenlight and Bedrock Gateway in preview at re:Invent 2026. Kiro replaced Q Developer's IDE plugins and Quick Suite replaced Q Business as the default recommendations.
- **Custom silicon**: Graviton5 instances and Trainium3, with more Graviton5 families and Nitro v7 at re:Invent 2026.
- **Analytics consolidation**: SageMaker Unified Studio as the shared data and AI workspace, zero-ETL integrations everywhere, and DuckDB arriving in Athena (preview) and Redshift.
- **Portfolio pruning**: dozens of services moved to maintenance or shut down, as the table above shows.

Several re:Invent 2026 launches are still in preview. Check the AWS News Blog for their status before planning production use.

## Conclusion

AWS looks overwhelming because it is many products under one roof, but most systems are built from a small core: IAM for identity, a VPC for networking, ECS, Lambda or EC2 for compute, S3 for storage, Aurora or DynamoDB for data, SQS and EventBridge for integration, CloudFront and Route 53 at the edge, and CloudWatch for observability. Learn that core well, set up multiple accounts and cost alerts early, and reach for the specialised services (Kinesis, Neptune, Bedrock, Batch, Redshift) only when a concrete use case calls for them.

When choosing, ask three questions: how much of the stack do you want to operate yourself, what are the access patterns and scale, and is the service still on AWS's active list? The answers usually narrow a dozen options to one or two, and the decision tables above should get you the rest of the way.

## Sources

- [AWS Global Infrastructure](https://aws.amazon.com/about-aws/global-infrastructure/)
- [AWS product lifecycle](https://aws.amazon.com/products/lifecycle), [Services in maintenance](https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html), [Services in sunset](https://docs.aws.amazon.com/general/latest/gr/sunset_services.html) and [Services in full shutdown](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html)
- [AWS App Runner availability change](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html)
- [Top announcements of AWS re:Invent 2025](https://aws.amazon.com/blogs/aws/top-announcements-of-aws-reinvent-2025/)
- [InfoQ: AWS re:Invent 2026 highlights](https://www.infoq.com/news/2026/12/aws-reinvent-2026-highlights/) and [About Amazon: re:Invent 2026 news](https://www.aboutamazon.com/news/aws/aws-re-invent-2026-ai-news-updates)
- [Amazon Nova 2 in Amazon Bedrock](https://aws.amazon.com/about-aws/whats-new/2025/12/nova-2-foundation-models-amazon-bedrock) and [Introducing Amazon Quick Suite](https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-quick-suite-agentic-ai-powered-workspace)
- [Amazon SQS 1 MiB payloads](https://aws.amazon.com/about-aws/whats-new/2025/08/amazon-sqs-max-payload-size-1mib)
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
- [Amazon S3 User Guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [Amazon DynamoDB Developer Guide](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [AWS Shared Responsibility Model](https://aws.amazon.com/compliance/shared-responsibility-model/)
