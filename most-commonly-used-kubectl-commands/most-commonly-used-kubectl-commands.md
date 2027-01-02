---
title: The Most Commonly Used kubectl Commands - Contexts, Inspecting, Applying, Rollouts, Debugging and Output Formatting
date: 2027-01-02
summary: A practical guide to the kubectl commands you use every day, from switching contexts and reading resources to applying manifests, rolling out releases, debugging Pods, draining nodes and shaping output with JSONPath, with real examples and the mistakes to avoid.
tag: kubernetes, kubectl, devops, containers, cli
draft: false
related: kubernetes-basics,kubernetes-interview-questions,how-docker-works-internally,most-commonly-used-git-commands,load-balancing-explained
---

## Introduction

`kubectl` is the command-line client for Kubernetes. Whether you run a kind cluster on a laptop or a fleet of managed clusters on a cloud, almost everything you do to a cluster by hand goes through it: looking at what is running, applying manifests, rolling out a new image, reading logs, opening a shell in a container, draining a node before maintenance.

`kubectl --help` lists around forty top-level commands, many with a dozen subcommands and dozens of flags. Day-to-day work uses a much smaller set, and the same twenty or so commands with the same handful of flags cover most of what engineers type. This article goes through those commands grouped by the job they do. For each one you get what it does, when to use it, example commands with realistic names, and the traps that catch people.

If you are new to Kubernetes objects themselves (Pods, Deployments, Services, probes), start with *[Kubernetes Basics Explained](/blog/kubernetes-basics)*, which covers the architecture this article takes for granted. This one is the companion for the terminal, in the same spirit as *[The Most Commonly Used Git Commands Every Developer Should Know](/blog/most-commonly-used-git-commands)*.

The examples use a fictional online shop running in a namespace called `shop`: an `orders-api` Deployment, a `payments-worker` Deployment, a `postgres` StatefulSet, and the Services in front of them. The commands and flags were checked against kubectl v1.38.0, the current stable release at the time of writing.

## How kubectl Works

It helps to know what kubectl actually does, because most confusing behaviour follows from it.

kubectl is **only an API client**. It never talks to nodes, containers or etcd directly. Every command turns into one or more HTTPS requests to the cluster's **kube-apiserver**:

| You type | kubectl sends |
| --- | --- |
| `kubectl get pods -n shop` | `GET /api/v1/namespaces/shop/pods` |
| `kubectl get deploy orders-api -n shop` | `GET /apis/apps/v1/namespaces/shop/deployments/orders-api` |
| `kubectl delete pod orders-api-7d9c4-x2k8p` | `DELETE /api/v1/namespaces/shop/pods/orders-api-7d9c4-x2k8p` |
| `kubectl apply -f orders-api.yaml` | a `GET` to read the live object, then a `PATCH` (or a `POST` to create it) |
| `kubectl logs`, `exec`, `port-forward` | requests to Pod **subresources** (`/log`, `/exec`, `/portforward`), which the API server relays to the kubelet on the Pod's node |

You can watch this happen by raising the verbosity. `-v=6` prints each request URL and status code, `-v=8` adds request and response bodies (truncated), and `-v=9` prints everything:

```bash
kubectl get pods -n shop -v=6
# I0102 18:08:58.991215 round_trippers.go:632] "Response" verb="GET" url="https://127.0.0.1:6443/api/v1/namespaces/shop/pods?limit=500" status="200 OK" milliseconds=4
```

This is the quickest way to answer "which cluster is this really talking to?" and "why is this slow?".

Three more ideas shape everything below:

- **kubeconfig** tells kubectl where the API server is and who you are. It lives in `~/.kube/config` unless the `KUBECONFIG` environment variable or the `--kubeconfig` flag points elsewhere. The section on contexts covers it.
- **Resource types** can be written in several ways: `pods`, `pod`, `po` and `Pod` all work, and so do fully qualified names such as `deployments.apps` or `deployments.v1.apps`. Short names (`deploy`, `svc`, `cm`, `ns`, `sts`, `ds`, `ing`, `pvc`, `hpa`, `sa`) save a lot of typing. `kubectl api-resources` lists them all.
- **Objects are addressed as `TYPE NAME` or `TYPE/NAME`.** `kubectl get deploy orders-api` and `kubectl get deploy/orders-api` are the same, and the slash form lets you mix types: `kubectl get deploy/orders-api svc/orders-api`.

Most commands also accept the same core flags, which are worth learning once:

| Flag | Meaning |
| --- | --- |
| `-n, --namespace` | Namespace to act in (defaults to the context's namespace, else `default`) |
| `-A, --all-namespaces` | Every namespace (read commands only) |
| `-l, --selector` | Filter by labels, e.g. `-l app=orders-api,tier!=frontend` |
| `-f, --filename` | A file, directory or URL of manifests; `-f -` reads stdin |
| `-R, --recursive` | With `-f` on a directory, descend into subdirectories |
| `-k, --kustomize` | A kustomization directory instead of plain files |
| `-o, --output` | Output format: `wide`, `yaml`, `json`, `name`, `jsonpath`, `custom-columns` ... |
| `--dry-run=client\|server` | Show what would happen without persisting it |
| `--context` | Use a kubeconfig context for this one command |

### Version Skew

kubectl is supported within **one minor version** of the API server, in either direction. A v1.38 kubectl is fine against 1.37, 1.38 and 1.39 clusters; against a 1.35 cluster it may work, but nobody tests that combination. `kubectl version` prints both sides and warns when the skew is too large:

```bash
kubectl version
# Client Version: v1.38.0
# Kustomize Version: v5.8.3
# Server Version: v1.37.4
```

## Setting Up kubectl

### Shell Completion and an Alias

Tab completion is the single biggest productivity boost. kubectl completes commands, flags, resource types and even live object names from the cluster:

```bash
# zsh (add to ~/.zshrc)
source <(kubectl completion zsh)

# bash (needs the bash-completion package)
source <(kubectl completion bash)

# A short alias, with completion wired to it
alias k=kubectl
complete -o default -F __start_kubectl k   # bash; zsh picks up the alias automatically
```

The rest of this article spells out `kubectl` for clarity, but most people type `k`.

### kuberc: Preferences Separate from Credentials

Recent kubectl releases read a second file, `~/.kube/kuberc`, for **user preferences**: default flag values and aliases. It is kept apart from kubeconfig on purpose, so that a kubeconfig handed to you by a cloud provider or CI system carries credentials, and your personal habits live elsewhere. The `kubectl kuberc` command edits it:

```bash
# Always ask for confirmation before deleting
kubectl kuberc set --section defaults --command delete --option interactive=true

# Use server-side apply by default
kubectl kuberc set --section defaults --command apply --option server-side=true

# An alias: "kubectl getn" lists nodes in wide format
kubectl kuberc set --section aliases --name getn --command get --prependarg nodes --option output=wide

kubectl kuberc view
```

The first `set` creates `~/.kube/kuberc` if it doesn't exist. Setting `KUBERC=off` in the environment turns the file off, which is worth doing in scripts that must behave the same on every machine: a personal default such as `server-side=true` or `interactive=true` would otherwise change what the script does.

## Contexts, Clusters and Namespaces

A kubeconfig file holds three lists and a pointer:

- **clusters**: API server URLs and their CA certificates.
- **users**: credentials (client certificates, tokens, or an `exec` plugin such as a cloud provider's login helper).
- **contexts**: named triples of *cluster + user + default namespace*.
- **current-context**: the context kubectl uses when you don't pass `--context`.

Every "I just deleted something in production" story starts with the wrong current context, so these are the commands to be fluent in.

### kubectl config get-contexts and current-context

**Use case:** See which clusters you can reach and which one you're pointed at right now.

```bash
kubectl config get-contexts
# CURRENT   NAME                 CLUSTER              AUTHINFO             NAMESPACE
#           kind-dev             kind-dev             kind-dev             shop
# *         shop-staging         shop-staging         staging-admin        shop
#           shop-prod            shop-prod            prod-readonly        shop

kubectl config current-context
# shop-staging
```

Put the current context in your shell prompt (tools such as `kube-ps1` or the Kubernetes segment of Starship do this). It is cheap insurance.

### kubectl config use-context

**Use case:** Switch the default cluster for every following command.

```bash
kubectl config use-context kind-dev
# Switched to context "kind-dev".
```

`use-context` rewrites the kubeconfig file, so it changes *every* terminal that shares it. When you need to touch a second cluster for one command, prefer the flag, which changes nothing on disk:

```bash
kubectl --context shop-prod get deploy -n shop
```

### kubectl config set-context --current --namespace

**Use case:** Stop typing `-n shop` on every command.

```bash
kubectl config set-context --current --namespace=shop
# Context "kind-dev" modified.

kubectl get pods          # now lists Pods in "shop"
```

The namespace is stored in the context, so it sticks until you change it. The popular `kubectx` and `kubens` tools are wrappers around exactly these two operations.

### kubectl config view

**Use case:** Inspect the merged configuration kubectl is actually using, for example to find an API server URL.

```bash
# Everything, with certificate data and tokens redacted
kubectl config view

# Only the parts the current context uses
kubectl config view --minify

# Just the API server of the current context
kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}'
# https://127.0.0.1:6443
```

`KUBECONFIG` may list several files separated by `:` (`;` on Windows). kubectl merges them, which is how a kind config, a staging config and a production config can live in separate files:

```bash
export KUBECONFIG=~/.kube/config:~/.kube/shop-prod.yaml
kubectl config get-contexts   # contexts from both files

# Flatten the merge into one self-contained file
kubectl config view --flatten > ~/.kube/merged.yaml
```

### Tidying Up Contexts

```bash
kubectl config rename-context gke_acme-shop_europe-west1_prod shop-prod
kubectl config delete-context old-demo
kubectl config delete-cluster old-demo
kubectl config delete-user old-demo
```

Cloud CLIs generate long context names. Renaming them to something short and obvious (`shop-prod`) makes the prompt readable and mistakes rarer.

### kubectl cluster-info

**Use case:** Confirm that the cluster answers and see where the control plane lives.

```bash
kubectl cluster-info
# Kubernetes control plane is running at https://127.0.0.1:6443
# CoreDNS is running at https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy

# The API server's own health checks
kubectl get --raw='/readyz?verbose'
```

## Discovering the API

### kubectl api-resources

**Use case:** Find the exact name, short name, API group and scope of a resource type, including custom resources installed by operators.

```bash
kubectl api-resources
# NAME          SHORTNAMES   APIVERSION   NAMESPACED   KIND
# configmaps    cm           v1           true         ConfigMap
# pods          po           v1           true         Pod
# deployments   deploy       apps/v1      true         Deployment
# ...

# Only cluster-scoped types (nodes, namespaces, clusterroles, CRDs ...)
kubectl api-resources --namespaced=false

# Only types from one API group
kubectl api-resources --api-group=networking.k8s.io

# Every namespaced type you can list, as plain names
kubectl api-resources --namespaced=true --verbs=list -o name
```

The last form is the basis of a real "show me everything in this namespace" command, because `kubectl get all` is not that (see *kubectl get* below):

```bash
kubectl api-resources --namespaced=true --verbs=list -o name \
  | xargs -n 1 kubectl get -n shop --ignore-not-found --show-kind -o name
```

Expect a warning that the v1 `Endpoints` API is deprecated in favour of `EndpointSlice` as the loop passes it; the list itself is still complete.

### kubectl explain

**Use case:** Read the schema documentation for any field without leaving the terminal. It's faster than searching the web, and it always matches the API version your cluster serves, including CRDs that publish a schema.

```bash
kubectl explain deployment.spec.strategy
# GROUP:      apps
# KIND:       Deployment
# VERSION:    v1
#
# FIELD: strategy <DeploymentStrategy>
#
# DESCRIPTION:
#     strategy to use to replace existing Deployment pods with new ones.
#     DeploymentStrategy describes how to replace existing pods with new ones.
#
# FIELDS:
#   rollingUpdate <RollingUpdateDeployment>
#     rollingUpdate config params. Present only if type = RollingUpdate.
#
#   type  <string>
# ...

# The whole tree of fields below a path
kubectl explain pod.spec.containers.livenessProbe --recursive

# A specific API version
kubectl explain hpa.spec.metrics --api-version=autoscaling/v2
```

## Reading Cluster State

### kubectl get

**Use case:** List objects and their headline status. This is the command you'll run most often.

```bash
# Pods in the current namespace
kubectl get pods
# NAME                               READY   STATUS    RESTARTS   AGE
# orders-api-6c8f9d7b54-2xq9k        1/1     Running   0          3h12m
# orders-api-6c8f9d7b54-f7l2m        1/1     Running   0          3h12m
# payments-worker-5b4d8c9f6d-kt8zw   0/1     Pending   0          4m
# postgres-0                         1/1     Running   0          6d

# More columns: Pod IP and node
kubectl get pods -o wide

# Several types at once
kubectl get deploy,sts,svc,ing -n shop

# One object
kubectl get deploy orders-api

# Every namespace
kubectl get pods -A

# Nodes, with their roles, versions and internal IPs
kubectl get nodes -o wide
```

**Filtering** is where `get` becomes powerful. Label selectors (`-l`) filter on labels you set; field selectors (`--field-selector`) filter on a small set of built-in fields, which for Pods includes `status.phase`, `spec.nodeName`, `metadata.name` and `metadata.namespace`:

```bash
# Label equality, inequality and set membership
kubectl get pods -l app=orders-api
kubectl get pods -l 'app in (orders-api,payments-worker),tier!=canary'
kubectl get pods -l '!experimental'          # label not present

# Pods that are not Running, across the cluster
kubectl get pods -A --field-selector=status.phase!=Running

# Everything scheduled on one node
kubectl get pods -A --field-selector spec.nodeName=worker-3 -o wide
```

**Labels as columns** help when you're debugging selectors:

```bash
kubectl get pods --show-labels
kubectl get pods -L app,version           # one column per label key
```

**Sorting** takes a JSONPath expression:

```bash
# Most restarted Pods last
kubectl get pods --sort-by='.status.containerStatuses[0].restartCount'

# Newest objects last
kubectl get pods --sort-by=.metadata.creationTimestamp
```

**Watching** keeps the command open and prints a new line each time an object changes. It's useful during a rollout or while a Pod is stuck:

```bash
kubectl get pods -l app=orders-api -w
```

#### `kubectl get all` Is Not All

`kubectl get all` expands to a fixed **category** of common types: Pods, Services, Deployments, ReplicaSets, StatefulSets, DaemonSets, Jobs, CronJobs, HorizontalPodAutoscalers and ReplicationControllers (`kubectl api-resources --categories=all` lists them). It leaves out ConfigMaps, Secrets, Ingresses, PersistentVolumeClaims, ServiceAccounts, Roles and most custom resources. An empty `get all` does not mean an empty namespace. Use the `api-resources` loop from the previous section when you need the real inventory.

### Output Formats

Default table output is for humans. The `-o` flag turns `get` (and most commands that print objects) into a data source for scripts.

```bash
# The full object as stored, including status
kubectl get deploy orders-api -o yaml
kubectl get deploy orders-api -o json

# Just TYPE/NAME, ideal for piping into other commands
kubectl get pods -l app=orders-api -o name
# pod/orders-api-6c8f9d7b54-2xq9k
# pod/orders-api-6c8f9d7b54-f7l2m
```

**JSONPath** extracts specific fields. `{...}` wraps an expression, `[*]` iterates a list, `?(@.x=="y")` filters, and `{range}`/`{end}` loops with your own formatting:

```bash
# The image of every container in a Deployment
kubectl get deploy orders-api -o jsonpath='{.spec.template.spec.containers[*].image}'
# registry.example.com/orders-api:1.4.2

# Every Pod name, one per line
kubectl get pods -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}'

# Node name and internal IP, tab separated
kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.status.addresses[?(@.type=="InternalIP")].address}{"\n"}{end}'

# Decode one key of a Secret
kubectl get secret orders-db -o jsonpath='{.data.password}' | base64 -d
```

**Custom columns** build your own table, which reads better than raw JSONPath when you want several fields per object:

```bash
kubectl get pods -o custom-columns='NAME:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[*].image,RESTARTS:.status.containerStatuses[*].restartCount'
# NAME                          NODE       IMAGE                                   RESTARTS
# orders-api-6c8f9d7b54-2xq9k   worker-1   registry.example.com/orders-api:1.4.2   0
# ...
```

kubectl's JSONPath dialect has no arithmetic and limited filtering. When an expression gets awkward, switch to `-o json` and `jq`, which is the better tool for anything non-trivial:

```bash
# Containers without a memory limit, across the cluster
kubectl get pods -A -o json | jq -r '
  .items[] | .metadata.namespace as $ns | .metadata.name as $pod
  | .spec.containers[] | select(.resources.limits.memory == null)
  | "\($ns)/\($pod) \(.name)"'
```

Other formats exist for special cases: `go-template` for Go template syntax, `jsonpath-as-json`, the `-file` variants that read the template from a file, and `kyaml`, a stricter, quoting-safe YAML dialect added in recent releases. `--no-headers` drops the header row of table output, which helps with `wc -l` and `awk`.

### kubectl describe

**Use case:** Get a human-readable report of one object, including related information that `get -o yaml` doesn't show: for a Pod, its container states, last termination reason, volumes, conditions and, most importantly, **recent events**.

```bash
kubectl describe pod payments-worker-5b4d8c9f6d-kt8zw
# Name:             payments-worker-5b4d8c9f6d-kt8zw
# Namespace:        shop
# Status:           Pending
# ...
# Events:
#   Type     Reason            Age   From               Message
#   ----     ------            ----  ----               -------
#   Warning  FailedScheduling  4m    default-scheduler  0/3 nodes are available: 3 Insufficient memory. ...

# Describe every Pod matching a label
kubectl describe pods -l app=orders-api

# Other useful targets
kubectl describe node worker-3           # capacity, allocated resources, taints, conditions
kubectl describe svc orders-api          # selector and the endpoints behind it
kubectl describe deploy orders-api       # strategy, conditions, old and new ReplicaSets
```

When a Pod is `Pending`, `ContainerCreating`, `ImagePullBackOff` or `CrashLoopBackOff`, `describe` is the first command to run. The Events section usually names the problem in plain words: insufficient CPU, a missing Secret, an image that doesn't exist, a failed probe.

### kubectl events

**Use case:** See recent cluster events in time order, filtered to what you care about.

```bash
# Events in the current namespace, oldest first
kubectl events

# Only warnings, across every namespace
kubectl events -A --types=Warning

# Events about one object
kubectl events --for pod/payments-worker-5b4d8c9f6d-kt8zw

# Keep streaming new events
kubectl events -w
```

`kubectl events` replaced the older habit of `kubectl get events --sort-by=.lastTimestamp`, which still works but sorts awkwardly and has no `--for`. Keep in mind that events are short-lived: the API server keeps them for one hour by default, so read them soon after the incident or ship them to a log store.

## Creating and Changing Resources

Kubernetes offers two styles. **Declarative**: keep manifests in files (usually in Git) and tell kubectl to make the cluster match them with `apply`. **Imperative**: tell kubectl exactly what to do right now with `create`, `scale`, `set`, `edit` and friends. Teams run production declaratively, and the imperative commands are best for experiments, emergencies and generating YAML. Be aware that an imperative change to an object that a GitOps tool (Argo CD, Flux) manages will be reverted at its next sync.

### kubectl apply

**Use case:** Create or update objects so they match your manifests. It's idempotent: run it twice and the second run changes nothing.

```bash
# One file
kubectl apply -f orders-api.yaml

# Every manifest in a directory tree
kubectl apply -f k8s/ -R

# A kustomization (base plus overlays)
kubectl apply -k overlays/prod

# From stdin
cat orders-api.yaml | kubectl apply -f -

# See what the API server would do, with admission and validation, without saving anything
kubectl apply -f orders-api.yaml --dry-run=server
```

A typical manifest:

```yaml
# orders-api.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
  namespace: shop
  labels:
    app: orders-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orders-api
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      containers:
        - name: orders-api
          image: registry.example.com/orders-api:1.4.2
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: 250m
              memory: 512Mi
            limits:
              memory: 512Mi
---
apiVersion: v1
kind: Service
metadata:
  name: orders-api
  namespace: shop
spec:
  selector:
    app: orders-api
  ports:
    - port: 80
      targetPort: 8080
```

```bash
kubectl apply -f orders-api.yaml
# deployment.apps/orders-api created
# service/orders-api created

kubectl apply -f orders-api.yaml
# deployment.apps/orders-api unchanged
# service/orders-api unchanged
```

#### Client-Side versus Server-Side Apply

`apply` has to work out which fields to change and, just as important, which fields to **remove** because you deleted them from the file. It does this in one of two ways:

- **Client-side apply** (the default). kubectl stores the last file you applied in the `kubectl.kubernetes.io/last-applied-configuration` annotation, then computes a three-way diff between that annotation, the file, and the live object. It works, but the annotation can grow large (annotations are capped at 256 KiB in total, which very large ConfigMaps or CRDs can hit), and it only knows about changes made through `apply`.
- **Server-side apply** (`--server-side`). The API server does the merge and tracks **which manager owns which field** in `metadata.managedFields`. If you try to set a field that another manager owns, for example `replicas` owned by the HorizontalPodAutoscaler, you get a conflict instead of a silent fight.

```bash
kubectl apply -f orders-api.yaml --server-side
# deployment.apps/orders-api serverside-applied
# service/orders-api serverside-applied

# A second manager (CI) tries to change the image that "kubectl" owns
kubectl apply -f orders-api-1.5.0.yaml --server-side --field-manager=ci-pipeline
# error: Apply failed with 1 conflict: conflict with "kubectl": .spec.template.spec.containers[name="orders-api"].image
# ...

# Take ownership of conflicting fields on purpose
kubectl apply -f orders-api.yaml --server-side --force-conflicts

```

Server-side apply is the better default for new setups, and it's what controllers and GitOps tools use. If you run a Deployment with an HPA, remove `replicas` from the manifest entirely, whichever apply you use, so that each apply doesn't reset the replica count.

#### Pruning

`apply --prune` deletes objects that were previously applied but are no longer in your files. It must be combined with `-l` or `--all`, and a wrong selector can delete far more than you meant to. Treat it with care, or leave pruning to a GitOps tool designed for it.

### kubectl diff

**Use case:** Preview exactly what `apply` would change in the live cluster. Run it before every production apply.

```bash
kubectl diff -f orders-api.yaml
# diff -u -N /tmp/LIVE-1234/apps.v1.Deployment.shop.orders-api /tmp/MERGED-5678/apps.v1.Deployment.shop.orders-api
# ...
# -        image: registry.example.com/orders-api:1.4.2
# +        image: registry.example.com/orders-api:1.5.0

kubectl diff -k overlays/prod
kubectl diff -f orders-api.yaml --server-side
```

`diff` performs a server-side dry run, so it includes defaulting and admission webhooks, and it shows what would really change rather than a textual comparison of files. Secrets are masked unless you pass `--show-secrets`. The exit code is designed for CI: **0** means no differences, **1** means differences were found, and anything higher means kubectl or diff failed. Set `KUBECTL_EXTERNAL_DIFF` to use a different diff program, for example `KUBECTL_EXTERNAL_DIFF="colordiff -N -u"`.

### kubectl create

**Use case:** Create an object imperatively, either from a file (failing if it already exists, unlike `apply`) or from a built-in generator.

```bash
kubectl create namespace shop
kubectl create deployment orders-api --image=registry.example.com/orders-api:1.4.2 --replicas=3 --port=8080
kubectl create configmap orders-config --from-literal=PAYMENT_TIMEOUT_MS=3000 --from-literal=LOG_LEVEL=info
kubectl create configmap nginx-conf --from-file=nginx.conf
kubectl create secret generic orders-db --from-literal=username=orders --from-literal=password='s3cr3t'
kubectl create secret docker-registry regcred --docker-server=registry.example.com --docker-username=ci --docker-password="$REGISTRY_TOKEN"
kubectl create secret tls shop-tls --cert=tls.crt --key=tls.key
kubectl create job orders-reindex --image=registry.example.com/orders-tools:1.4.2 -- ./reindex --all
kubectl create cronjob orders-cleanup --image=registry.example.com/orders-tools:1.4.2 --schedule='0 3 * * *' -- ./cleanup
kubectl create serviceaccount orders-api
kubectl create role pod-reader --verb=get,list,watch --resource=pods
kubectl create rolebinding orders-api-pod-reader --role=pod-reader --serviceaccount=shop:orders-api
```

The most valuable trick in this article: **combine a generator with `--dry-run=client -o yaml` to write a manifest for you.** Nothing is sent to the cluster, and you get a correct skeleton to edit and commit:

```bash
kubectl create deployment orders-api --image=registry.example.com/orders-api:1.4.2 \
  --replicas=3 --port=8080 --dry-run=client -o yaml > orders-api.yaml
```

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app: orders-api
  name: orders-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orders-api
  strategy: {}
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      containers:
      - image: registry.example.com/orders-api:1.4.2
        name: orders-api
        ports:
        - containerPort: 8080
        resources: {}
status: {}
```

It works just as well for Secrets, where it saves you base64-encoding values by hand:

```bash
kubectl create secret generic orders-db --from-literal=password='s3cr3t' --dry-run=client -o yaml
# apiVersion: v1
# data:
#   password: czNjcjN0
# kind: Secret
# metadata:
#   name: orders-db
```

Remember that base64 is encoding, not encryption. Don't commit that output to Git unless something like Sealed Secrets or SOPS encrypts it first.

A related trick: `kubectl create job --from` runs a CronJob's Job template right now, which is the standard way to test or re-run a scheduled job:

```bash
kubectl create job orders-cleanup-manual --from=cronjob/orders-cleanup
```

### kubectl run

**Use case:** Start a single Pod from an image. Today it's mainly for throwaway debugging Pods, not for running applications.

```bash
# An interactive shell in a fresh Pod, deleted when you exit
kubectl run netcheck --rm -it --restart=Never --image=busybox:1.37 -- sh

# Check DNS and a Service from inside the cluster
kubectl run curl --rm -it --restart=Never --image=curlimages/curl -- \
  curl -s http://orders-api.shop.svc.cluster.local/actuator/health

# Generate a Pod manifest
kubectl run orders-api --image=registry.example.com/orders-api:1.4.2 --port=8080 --dry-run=client -o yaml
```

`--rm` deletes the Pod when the session ends, `-it` attaches your terminal, and `--restart=Never` makes it a plain Pod that runs once. Everything after `--` is the container's command.

### kubectl expose

**Use case:** Create a Service for an existing Deployment, Pod or ReplicaSet, reusing its labels as the selector.

```bash
kubectl expose deployment orders-api --port=80 --target-port=8080
kubectl expose deployment orders-api --name=orders-api-public --type=LoadBalancer --port=443 --target-port=8080

# Generate the Service YAML instead
kubectl expose deployment orders-api --port=80 --target-port=8080 --dry-run=client -o yaml
```

### kubectl edit

**Use case:** Open the live object in your editor, change it, and save to apply the change. It's convenient for a quick experiment, but the change exists only in the cluster.

```bash
kubectl edit deploy orders-api
KUBE_EDITOR="code --wait" kubectl edit cm orders-config
```

kubectl uses `KUBE_EDITOR`, then `EDITOR`, then falls back to `vi`. If the saved YAML is invalid, kubectl reopens it with the error at the top; if you quit, it keeps a copy in a temporary file. Any manual edit drifts from your manifests, and the next `apply` from Git will undo it, so copy the fix into your files.

### kubectl patch

**Use case:** Change specific fields from the command line or a script without editing a whole manifest.

```bash
# Strategic merge patch (the default): merges lists by their key, e.g. containers by name
kubectl patch deploy orders-api -p '{"spec":{"template":{"spec":{"containers":[{"name":"orders-api","image":"registry.example.com/orders-api:1.5.0"}]}}}}'

# JSON merge patch (RFC 7386): replaces lists wholesale; the only merge type for custom resources
kubectl patch deploy orders-api --type=merge -p '{"spec":{"replicas":5}}'

# JSON patch (RFC 6902): explicit operations on paths; "/env/-" appends, and fails if the env list doesn't exist yet
kubectl patch deploy orders-api --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/env/-","value":{"name":"FEATURE_FAST_CHECKOUT","value":"true"}}]'

# Patch from a file
kubectl patch deploy orders-api --patch-file=resources-patch.yaml

# Clear the finalizers of a stuck object (only once you know why it is stuck)
kubectl patch pvc data-postgres-0 --type=merge -p '{"metadata":{"finalizers":null}}'

# Patch a subresource, e.g. scale
kubectl patch deploy orders-api --subresource=scale --type=merge -p '{"spec":{"replicas":4}}'
```

| Patch type | Lists | Works on custom resources | Use when |
| --- | --- | --- | --- |
| `strategic` (default) | Merged by key (`name`, `containerPort` ...) | No | Changing one container in a built-in type |
| `merge` | Replaced entirely | Yes | Simple field changes, CRDs, setting a field to `null` to delete it |
| `json` | Addressed by index | Yes | Precise add, remove or replace operations |

### kubectl replace

**Use case:** Replace a whole object with the contents of a file. Unlike `apply`, fields missing from the file are removed, and it fails if the object doesn't exist.

```bash
kubectl replace -f orders-api.yaml

# Delete and recreate, for fields that cannot be changed in place (such as a Job's template)
kubectl replace --force -f orders-reindex-job.yaml
```

`replace` checks `metadata.resourceVersion`, when the file includes it, and refuses to overwrite an object someone else changed since you read it. That makes the classic get, edit, replace loop safe.

### kubectl set

**Use case:** Quick, typed edits of the most common fields of Pod templates.

```bash
# Change an image: the most common way to trigger a rollout by hand
kubectl set image deploy/orders-api orders-api=registry.example.com/orders-api:1.5.0

# Environment variables
kubectl set env deploy/orders-api LOG_LEVEL=debug
kubectl set env deploy/orders-api LOG_LEVEL-              # remove it
kubectl set env deploy/orders-api --from=configmap/orders-config
kubectl set env deploy/orders-api --list                  # show current values

# Requests and limits
kubectl set resources deploy/orders-api -c orders-api --requests=cpu=250m,memory=512Mi --limits=memory=512Mi

# ServiceAccount
kubectl set serviceaccount deploy/orders-api orders-api
```

Each of these modifies the Pod template, so on a Deployment each one starts a **new rollout**. Several `set` commands in a row produce several rollouts unless you pause the Deployment first (see *kubectl rollout* below).

`set` also works offline on files with `--local`, which is handy in CI to bump an image without `sed`. Give it a file with only workload objects: a Service in the same file makes the command report an error, because a Service has no Pod template.

```bash
kubectl set image -f orders-api-deployment.yaml orders-api=registry.example.com/orders-api:1.5.0 --local -o yaml > orders-api-deployment.new.yaml
```

### kubectl label and kubectl annotate

**Use case:** Add, change or remove labels and annotations on live objects.

```bash
kubectl label pod orders-api-6c8f9d7b54-2xq9k debug=true
kubectl label pod orders-api-6c8f9d7b54-2xq9k debug-                         # remove
kubectl label deploy orders-api version=1.5.0 --overwrite                     # change an existing value
kubectl label nodes worker-3 workload=batch
kubectl label namespace shop pod-security.kubernetes.io/enforce=restricted

kubectl annotate deploy orders-api kubernetes.io/change-cause="Release 1.5.0: faster checkout"
kubectl annotate svc orders-api team=checkout --overwrite
```

Changing a label without `--overwrite` fails on purpose, so you don't clobber a value you didn't know about. One useful debugging trick: **remove the label that a ReplicaSet selects on** from one misbehaving Pod. The ReplicaSet no longer counts it and starts a replacement, and the Service stops sending it traffic, but the Pod keeps running so you can investigate it in peace:

```bash
kubectl label pod orders-api-6c8f9d7b54-2xq9k app=orders-api-quarantine --overwrite
```

### kubectl delete

**Use case:** Remove objects.

```bash
kubectl delete -f orders-api.yaml                 # everything defined in the file
kubectl delete deploy orders-api
kubectl delete pod orders-api-6c8f9d7b54-2xq9k    # its ReplicaSet creates a replacement
kubectl delete pods -l app=payments-worker
kubectl delete pods --field-selector=status.phase=Failed -A   # clean up failed Pods
kubectl delete job orders-reindex --ignore-not-found
kubectl delete ns demo                            # deletes EVERYTHING in the namespace

# Ask before each deletion
kubectl delete pods -l app=payments-worker -i
```

A few flags change what "delete" means:

- `--grace-period=N` overrides the Pod's `terminationGracePeriodSeconds` (30 seconds by default). The container receives `SIGTERM`, then `SIGKILL` when the period ends.
- `--now` is shorthand for `--grace-period=1`.
- `--force --grace-period=0` removes the Pod from the API immediately, **without waiting for the kubelet to confirm the container stopped**. The process may still be running on the node. For a StatefulSet this can mean two Pods with the same identity writing to the same volume. Only use it when the node is truly gone.
- `--cascade=background` (default) deletes the owner and lets the garbage collector remove dependents; `foreground` waits for the dependents to go first; `orphan` leaves the dependents running without an owner, for example to replace a Deployment's spec without killing its Pods.
- `--wait=false` returns immediately instead of waiting for finalizers.

When a `delete` hangs, something has a **finalizer** that hasn't finished. `kubectl get <type> <name> -o jsonpath='{.metadata.finalizers}'` shows what's blocking. A namespace stuck in `Terminating` usually contains a custom resource whose operator is no longer installed. Fix the cause before you reach for the finalizer patch shown under *kubectl patch*.

## Deploying and Scaling

### kubectl rollout

**Use case:** Watch, inspect, undo and restart the rollouts of Deployments, StatefulSets and DaemonSets.

```bash
# Block until the rollout finishes or fails; the exit code tells CI which
kubectl rollout status deploy/orders-api --timeout=5m
# Waiting for deployment "orders-api" rollout to finish: 1 of 3 updated replicas are available...
# Waiting for deployment "orders-api" rollout to finish: 2 of 3 updated replicas are available...
# deployment "orders-api" successfully rolled out

# Revisions and their change causes
kubectl rollout history deploy/orders-api
# REVISION  CHANGE-CAUSE
# 3         Release 1.4.2
# 4         Release 1.5.0: faster checkout

# The Pod template of one revision
kubectl rollout history deploy/orders-api --revision=3

# Go back to the previous revision, or to a specific one
kubectl rollout undo deploy/orders-api
kubectl rollout undo deploy/orders-api --to-revision=3

# Replace every Pod, e.g. to pick up a changed ConfigMap or Secret
kubectl rollout restart deploy/orders-api
kubectl rollout restart deploy -n shop          # every Deployment in the namespace

# Batch several changes into one rollout
kubectl rollout pause deploy/orders-api
kubectl set image deploy/orders-api orders-api=registry.example.com/orders-api:1.5.0
kubectl set resources deploy/orders-api -c orders-api --limits=memory=768Mi
kubectl rollout resume deploy/orders-api
```

How these work under the hood:

- Each change to a Deployment's Pod template creates a new **ReplicaSet**; the history is the list of old ReplicaSets, kept up to `spec.revisionHistoryLimit` (10 by default). `undo` copies an old ReplicaSet's template back into the Deployment, which creates a **new** revision number rather than going back to the old one.
- `CHANGE-CAUSE` comes from the `kubernetes.io/change-cause` annotation. The old `--record` flag is gone, so set the annotation yourself, as in the `annotate` example above, or let your CI do it.
- `rollout restart` doesn't kill Pods directly. It sets a `kubectl.kubernetes.io/restartedAt` annotation on the Pod template, which counts as a template change, so the usual rolling update replaces Pods while respecting `maxUnavailable` and readiness. This makes it the safe way to restart an application. Deleting all its Pods at once causes downtime.
- `rollout undo` in the cluster is fine in an emergency, but if Git still says 1.5.0, the next apply or GitOps sync rolls forward again. Revert in Git too.

### kubectl scale

**Use case:** Change the replica count of a Deployment, ReplicaSet or StatefulSet.

```bash
kubectl scale deploy/orders-api --replicas=5
kubectl scale sts/postgres --replicas=3

# Scale to zero to stop a workload without deleting it
kubectl scale deploy/payments-worker --replicas=0

# Only scale if the current count is what you expect (guards against races in scripts)
kubectl scale deploy/orders-api --current-replicas=5 --replicas=8

# Every Deployment with a label
kubectl scale deploy -l tier=batch --replicas=0
```

If an HPA manages the Deployment, it will override a manual scale within a minute or so. Change the HPA's `minReplicas` and `maxReplicas` instead.

### kubectl autoscale

**Use case:** Create a HorizontalPodAutoscaler quickly.

```bash
# 2 to 10 replicas, aiming for 70% of requested CPU
kubectl autoscale deploy/orders-api --min=2 --max=10 --cpu=70%

# Target CPU and memory utilization together
kubectl autoscale deploy/orders-api --min=2 --max=10 --cpu=60% --memory=70%

kubectl get hpa
# NAME         REFERENCE               TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
# orders-api   Deployment/orders-api   cpu: 41%/70%   2         10        3          2d
```

The HPA needs **Metrics Server** installed and **resource requests** on the containers, because utilization is measured against the request. If `TARGETS` shows `<unknown>`, one of the two is missing. Recent kubectl versions accept `--cpu` and `--memory` as a percentage (utilization) or a quantity such as `500m` or `200Mi` (average value); older versions only had `--cpu-percent`.

### kubectl wait

**Use case:** Block a script until a condition holds. It's the glue between steps in CI and in local setup scripts.

```bash
# Until the Deployment reports Available
kubectl wait --for=condition=Available deploy/orders-api --timeout=120s

# Until every Pod of an app is Ready
kubectl wait --for=condition=Ready pod -l app=orders-api --timeout=90s

# Until a Job completes
kubectl wait --for=condition=Complete job/orders-reindex --timeout=10m

# Until a field has a value
kubectl wait --for=jsonpath='{.status.phase}'=Bound pvc/data-postgres-0

# Until an object exists, or is gone
kubectl wait --for=create secret/orders-db --timeout=30s
kubectl wait --for=delete pod/orders-api-6c8f9d7b54-2xq9k --timeout=60s
```

`wait` exits non-zero on timeout, so a script with `set -e` stops there. For a Job that might fail rather than complete, waiting only for `Complete` hangs until the timeout. Watch for `condition=Failed` as well, or use `rollout status` for workloads.

## Debugging Applications

When something is wrong, most investigations follow the same path: `get` to spot the unhealthy object, `describe` and `events` to read why, `logs` to see what the process said, then `exec`, `port-forward` or `debug` to poke at it. The commands in this section cover the last three steps.

### kubectl logs

**Use case:** Read a container's stdout and stderr.

```bash
kubectl logs orders-api-6c8f9d7b54-2xq9k

# Follow, like tail -f
kubectl logs -f orders-api-6c8f9d7b54-2xq9k

# Last 100 lines, or the last 15 minutes, with timestamps
kubectl logs orders-api-6c8f9d7b54-2xq9k --tail=100
kubectl logs orders-api-6c8f9d7b54-2xq9k --since=15m --timestamps

# The previous container instance: essential for CrashLoopBackOff
kubectl logs orders-api-6c8f9d7b54-2xq9k --previous

# A specific container in a multi-container Pod, or all of them
kubectl logs orders-api-6c8f9d7b54-2xq9k -c istio-proxy
kubectl logs orders-api-6c8f9d7b54-2xq9k --all-containers

# By owner instead of by Pod name
kubectl logs deploy/orders-api                 # picks one Pod of the Deployment
kubectl logs deploy/orders-api --all-pods      # every Pod, each line prefixed with its source
kubectl logs job/orders-reindex

# By label, following several Pods at once
kubectl logs -l app=orders-api -f --prefix --max-log-requests=10
```

Points worth knowing:

- `deploy/orders-api` resolves to **one** Pod. That's perfect for "show me what the app is logging", because you don't have to chase a Pod name that changes on every rollout, but it's not the whole picture when you have ten replicas. Use `--all-pods` or `-l`.
- When following by label (`-l ... -f`), kubectl opens one stream per Pod and refuses to open more than `--max-log-requests` (5 by default) streams at once.
- `--previous` is the only way to see why a crashed container died, because the current instance has just started and has nothing useful to say yet. Combine it with `describe`, which shows the last state's exit code and reason (`OOMKilled`, `Error`, exit code `137` and so on).
- The kubelet rotates container logs, and logs disappear with the Pod. kubectl is a window on recent output, not a log archive. For history and searching across Pods, ship logs to a log system, or reach for a tool such as `stern`.

### kubectl exec

**Use case:** Run a command inside a running container, or open an interactive shell.

```bash
# Interactive shell
kubectl exec -it orders-api-6c8f9d7b54-2xq9k -- sh
kubectl exec -it deploy/orders-api -- bash

# One-off commands
kubectl exec orders-api-6c8f9d7b54-2xq9k -- env
kubectl exec orders-api-6c8f9d7b54-2xq9k -- cat /app/config/application.yaml
kubectl exec -it postgres-0 -- psql -U orders -d orders -c 'select count(*) from orders;'

# A specific container
kubectl exec -it orders-api-6c8f9d7b54-2xq9k -c orders-api -- sh

# Pipe data in through stdin
kubectl exec -i postgres-0 -- psql -U orders -d orders < migrations/042-add-index.sql
```

The `--` separates kubectl's arguments from the command to run: everything after it goes to the container untouched. `-i` keeps stdin open and `-t` allocates a terminal; use both for a shell, only `-i` when piping data in.

`exec` only works if the image contains the program you ask for. Minimal and distroless images often have no shell at all, which is what `kubectl debug` is for.

### kubectl port-forward

**Use case:** Reach a Pod or Service from your laptop without exposing it to the network. Good for hitting an admin endpoint, connecting a database GUI, or testing a service before it has an Ingress.

```bash
# localhost:8080 -> port 8080 of one Pod of the Service's backing Deployment
kubectl port-forward svc/orders-api 8080:80
curl -s localhost:8080/actuator/health

# Postgres on its default port
kubectl port-forward sts/postgres 5432:5432

# Let kubectl choose a free local port
kubectl port-forward pod/orders-api-6c8f9d7b54-2xq9k :8080
# Forwarding from 127.0.0.1:53117 -> 8080

# Several ports at once, and listening on all interfaces (careful)
kubectl port-forward deploy/orders-api 8080:8080 9090:9090 --address 0.0.0.0
```

The tunnel runs through the API server and the kubelet to **one Pod**, even when you name a Service. kubectl picks a Pod behind the Service and sticks to it, with no load balancing, and the tunnel breaks if that Pod dies. It's a developer tool, not a way to serve traffic. By default it listens only on `localhost`.

### kubectl cp

**Use case:** Copy files between your machine and a container: a heap dump out, a test fixture in.

```bash
# From a container to your machine
kubectl cp shop/orders-api-6c8f9d7b54-2xq9k:/tmp/heap.hprof ./heap.hprof

# From your machine to a container, choosing the container
kubectl cp ./fixtures/orders.json orders-api-6c8f9d7b54-2xq9k:/tmp/orders.json -c orders-api
```

`kubectl cp` runs `tar` inside the container through `exec`, so **the image must contain `tar`**, which distroless images don't. The workaround is to stream the file through `exec` yourself:

```bash
kubectl exec orders-api-6c8f9d7b54-2xq9k -- cat /tmp/heap.hprof > heap.hprof
```

### kubectl debug

**Use case:** Troubleshoot when `exec` isn't enough: the image has no shell or tools, the container keeps crashing, or the problem is on the node itself.

**Ephemeral containers.** Add a temporary container with your tools to a *running* Pod, without restarting it. With `--target`, it shares the process namespace of the application container, so you can see its processes with `ps`, inspect `/proc/<pid>/root` and run network tools in the same network namespace:

```bash
kubectl debug -it orders-api-6c8f9d7b54-2xq9k --image=busybox:1.37 --target=orders-api
# / # ps
# PID   USER     TIME  COMMAND
#     1 1000      2:13 java -jar /app/orders-api.jar
#    87 root      0:00 sh

# A richer toolbox image for network debugging
kubectl debug -it orders-api-6c8f9d7b54-2xq9k --image=nicolaka/netshoot --target=orders-api --profile=netadmin
```

Ephemeral containers can't be removed once added; they stay in the Pod's spec until the Pod is deleted.

**A debugging copy of the Pod.** When the container crashes on start, there's nothing to attach to. `--copy-to` creates a new Pod from the original's spec, optionally with a different command or image, so you can start it and look around:

```bash
# A copy with a shell instead of the crashing entrypoint
kubectl debug orders-api-6c8f9d7b54-2xq9k -it --copy-to=orders-api-debug --container=orders-api -- sh

# A copy with a different image for one container (e.g. a debug build)
kubectl debug orders-api-6c8f9d7b54-2xq9k --copy-to=orders-api-debug --set-image=orders-api=registry.example.com/orders-api:1.5.0-debug

# Clean up afterwards
kubectl delete pod orders-api-debug
```

**Node debugging.** `kubectl debug node/...` starts a Pod on that node in the host's namespaces, with the node's root filesystem mounted at `/host`. It's the way to read kubelet logs or check disk space on managed nodes you can't SSH into:

```bash
kubectl debug node/worker-3 -it --image=busybox:1.37
# / # chroot /host
# # df -h /var/lib/containerd
# # journalctl -u kubelet --since "10 min ago"
```

`--profile` sets the security context of the debug container: `general` (default), `baseline`, `restricted`, `netadmin` or `sysadmin`. Debug Pods are still subject to Pod Security admission and RBAC, so a locked-down namespace can refuse them.

### kubectl top

**Use case:** See live CPU and memory usage of nodes and Pods. It needs Metrics Server in the cluster.

```bash
kubectl top nodes
# NAME       CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
# worker-1   812m         20%      9461Mi          61%

kubectl top pods -n shop --sort-by=memory
kubectl top pods -n shop --containers        # per container, e.g. app versus sidecar
kubectl top pods -A --sort-by=cpu | head
```

The numbers are short averages sampled every few seconds, useful for "which Pod is eating the node?" but not for capacity planning. Compare them against requests and limits (`kubectl describe node` shows the totals allocated on each node) rather than against the node's capacity.

### kubectl attach and kubectl proxy

Two less common commands round out the debugging set:

```bash
# Attach to the main process's stdin/stdout, e.g. a Pod started with kubectl run -it
kubectl attach -it netcheck

# Serve the API on localhost:8001 with your credentials; handy for curl and quick scripts
kubectl proxy --port=8001
curl -s localhost:8001/api/v1/namespaces/shop/pods | jq '.items[].metadata.name'
```

## Node Maintenance

Before you upgrade, reboot or replace a node, you move the workloads off it safely. Three commands do that, and a fourth controls what can land on a node at all.

### kubectl cordon and kubectl uncordon

**Use case:** Stop new Pods from being scheduled on a node, without touching the Pods already there.

```bash
kubectl cordon worker-3
kubectl get nodes
# NAME       STATUS                     ROLES    AGE   VERSION
# worker-3   Ready,SchedulingDisabled   <none>   41d   v1.37.4

kubectl uncordon worker-3
```

### kubectl drain

**Use case:** Cordon a node and evict its Pods so that their controllers recreate them elsewhere.

```bash
kubectl drain worker-3 --ignore-daemonsets --delete-emptydir-data --timeout=10m
# node/worker-3 cordoned
# evicting pod shop/orders-api-6c8f9d7b54-f7l2m
# evicting pod shop/postgres-1
# ...
# node/worker-3 drained

# ... maintenance ...
kubectl uncordon worker-3
```

- `drain` uses the **Eviction API**, which respects **PodDisruptionBudgets**. If a PDB says at least two `orders-api` Pods must stay available and evicting one more would break that, drain waits and retries. This is what makes it safe, and it's also why drains can hang when a PDB can never be satisfied (for example `minAvailable: 1` on a Deployment with one replica).
- `--ignore-daemonsets` is almost always needed: DaemonSet Pods can't move, and they'd be recreated on the same node anyway.
- `--delete-emptydir-data` acknowledges that `emptyDir` volumes on the node will be lost.
- `--force` also deletes Pods that no controller manages. They won't come back anywhere, which is exactly why drain refuses to do it without the flag.
- `--pod-selector` limits the drain to matching Pods.

### kubectl taint

**Use case:** Keep Pods off a node unless they explicitly tolerate the taint: dedicated GPU nodes, nodes reserved for one team, or a node you want empty.

```bash
# Only Pods tolerating dedicated=batch may be scheduled here
kubectl taint nodes worker-5 dedicated=batch:NoSchedule

# Evict running Pods that don't tolerate it, too
kubectl taint nodes worker-5 dedicated=batch:NoExecute

# Remove the taint (note the trailing minus)
kubectl taint nodes worker-5 dedicated=batch:NoSchedule-

# See the taints on every node
kubectl get nodes -o custom-columns='NAME:.metadata.name,TAINTS:.spec.taints[*].key'
```

The effects are `NoSchedule` (new Pods must tolerate it), `PreferNoSchedule` (a soft version) and `NoExecute` (running Pods without a toleration are evicted too).

## Access and Security

### kubectl auth can-i

**Use case:** Check whether you, or someone else, may do something, before a deploy fails at 2 a.m.

```bash
kubectl auth can-i create deployments -n shop
# yes

kubectl auth can-i delete nodes
# no

# Everything you may do in a namespace
kubectl auth can-i --list -n shop

# Check on behalf of a ServiceAccount (needs impersonation rights)
kubectl auth can-i list secrets -n shop --as=system:serviceaccount:shop:orders-api

# Subresources
kubectl auth can-i create pods --subresource=exec -n shop
```

`can-i` asks the API server through a `SelfSubjectAccessReview` (or a `SubjectAccessReview` with `--as`), so the answer reflects the real authorizers, not a guess from reading Roles. It exits 0 for yes and 1 for no, which makes it useful in scripts.

### kubectl auth whoami

**Use case:** See which identity the cluster thinks you are. Very handy when cloud login plugins, OIDC or impersonation are involved.

```bash
kubectl auth whoami
# ATTRIBUTE   VALUE
# Username    pratik@example.com
# Groups      [platform-team system:authenticated]
```

### kubectl create token

**Use case:** Get a short-lived, audience-bound token for a ServiceAccount, for example to test an API call as that account or to give a CI job temporary access.

```bash
kubectl create token orders-api -n shop --duration=1h
kubectl create token orders-api -n shop --audience=https://vault.example.com
```

Tokens from the TokenRequest API expire and aren't stored in the cluster, which makes them far safer than the long-lived Secret-based tokens that older guides create.

## Kustomize Built In

kubectl ships with Kustomize, so overlays need no extra tool. A common layout:

```
k8s/
  base/
    kustomization.yaml     # lists orders-api.yaml, service.yaml
    orders-api.yaml
    service.yaml
  overlays/
    staging/kustomization.yaml
    prod/kustomization.yaml
```

```yaml
# k8s/overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: shop
resources:
  - ../../base
images:
  - name: registry.example.com/orders-api
    newTag: 1.5.0
replicas:
  - name: orders-api
    count: 6
```

```bash
# Render the final YAML without applying it
kubectl kustomize k8s/overlays/prod

# Diff and apply the overlay
kubectl diff -k k8s/overlays/prod
kubectl apply -k k8s/overlays/prod
```

Rendering with `kubectl kustomize` before applying is the quickest way to see what an overlay really produces. The Kustomize version embedded in kubectl lags the standalone release a little; `kubectl version --client` shows which one you have.

## Productivity Extras

### Plugins and Krew

Any executable on your `PATH` named `kubectl-<name>` becomes a `kubectl <name>` command. **Krew** is the plugin manager for the community's plugin index:

```bash
kubectl krew install ctx ns neat tree
kubectl ctx shop-staging          # switch context
kubectl ns shop                   # switch namespace
kubectl get deploy orders-api -o yaml | kubectl neat    # strip status and managedFields noise
kubectl tree deploy orders-api    # Deployment -> ReplicaSets -> Pods

kubectl plugin list               # what is installed
```

Plugins run with your credentials, so install them from sources you trust.

### Useful One-Liners

```bash
# Every image running in the cluster, with counts
kubectl get pods -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{end}' | sort | uniq -c | sort -rn

# Pods that are not Ready, across the cluster
kubectl get pods -A | grep -vE 'Running|Completed'

# Restart counts, highest last
kubectl get pods -A --sort-by='.status.containerStatuses[0].restartCount' | tail

# Which node each Pod of an app runs on
kubectl get pods -l app=orders-api -o custom-columns='POD:.metadata.name,NODE:.spec.nodeName'

# Show the events for every Pod that is not Running
kubectl get pods --field-selector=status.phase!=Running -o name | xargs -I{} kubectl events --for {}

# Delete all Evicted and other Failed Pods in a namespace
kubectl delete pods -n shop --field-selector=status.phase=Failed

# Export a live object as a clean manifest (with the neat plugin)
kubectl get cm orders-config -o yaml | kubectl neat > orders-config.yaml
```

## A Troubleshooting Playbook

Most incidents look like one of a handful of symptoms. This table maps each to the commands that usually find the cause.

| Symptom | What it usually means | Commands to run |
| --- | --- | --- |
| `Pending` | Can't be scheduled: not enough CPU or memory, taints, node selectors, unbound PVC | `describe pod` (Events), `get pvc`, `describe node`, `top nodes` |
| `ContainerCreating` for minutes | Volume can't mount, Secret or ConfigMap missing, CNI trouble | `describe pod`, `events --for pod/<name>` |
| `ImagePullBackOff` / `ErrImagePull` | Wrong image name or tag, private registry without `imagePullSecrets` | `describe pod`, `get pod -o jsonpath='{.spec.containers[*].image}'` |
| `CrashLoopBackOff` | The process keeps exiting, or the liveness probe kills it | `logs --previous`, `describe pod` (Last State, exit code), `debug --copy-to` |
| `OOMKilled`, exit code 137 | Memory limit exceeded | `describe pod`, `top pod --containers`, raise the limit or fix the leak |
| `Running` but `0/1 READY` | Readiness probe failing | `describe pod` (probe failures), `logs`, `port-forward` and hit the probe path |
| Service returns nothing | No ready endpoints: selector mismatch or no ready Pods | `describe svc`, `get endpointslices -l kubernetes.io/service-name=<svc>`, `get pods --show-labels` |
| Rollout stuck | New Pods never become ready, or quota prevents creating them | `rollout status`, `describe deploy`, `get rs`, `events`, `rollout undo` |
| `Terminating` forever | A finalizer isn't completing, or the node is gone | `get -o jsonpath='{.metadata.finalizers}'`, `get nodes` |
| `Forbidden` errors | RBAC | `auth whoami`, `auth can-i ... --as=...` |

A compact version of the usual sequence:

```bash
POD=payments-worker-5b4d8c9f6d-kt8zw
kubectl get pods -n shop                                    # what is unhealthy?
kubectl describe pod "$POD" -n shop                         # why, according to Kubernetes?
kubectl events -n shop --for "pod/$POD"                     # what happened, in order?
kubectl logs "$POD" -n shop --previous                      # what did the app say before dying?
kubectl debug -it "$POD" -n shop --image=busybox:1.37 --target=payments-worker   # look inside
```

## Common Mistakes

- **Running a command against the wrong context.** Show the context in your prompt, rename contexts to obvious names, and use `--context` for one-off commands against another cluster instead of `use-context`.
- **Forgetting `-n` and operating on `default`.** A Pod that "doesn't exist" is often in another namespace. Set the namespace on the context, or use `-A` to find it.
- **Editing live objects that Git or a GitOps tool owns.** `kubectl edit`, `set` and `scale` changes get reverted by the next sync. Fix the manifest.
- **Applying to production without `kubectl diff`.** It takes a second and shows defaults, webhooks and surprises the file alone doesn't.
- **Deleting all Pods to "restart" an app.** You get downtime. Use `kubectl rollout restart`, which rolls through them under the Deployment's strategy.
- **`--force --grace-period=0` as a habit.** It removes the API object while the process may keep running, which is dangerous for StatefulSets. Find out why the Pod won't terminate instead.
- **Trusting `kubectl get all`** to list a namespace's contents. It skips ConfigMaps, Secrets, Ingresses, PVCs and most custom resources.
- **Reading the current logs of a crash-looping container** and seeing nothing useful. Use `--previous`.
- **Using `port-forward` to a Service as a load test.** It connects to exactly one Pod.
- **Keeping `replicas` in the manifest of an HPA-managed Deployment**, so every apply resets the replica count.
- **Removing finalizers to unstick a delete** without knowing what the finalizer protects. You can leak cloud load balancers, disks or DNS records.
- **Committing `create secret --dry-run=client -o yaml` output to Git.** It's base64, not encryption.
- **A kubectl far older or newer than the cluster.** Stay within one minor version; `kubectl version` warns you.

## Quick Reference

| Task | Command |
| --- | --- |
| Which cluster am I on? | `kubectl config current-context` |
| Switch cluster | `kubectl config use-context <ctx>` |
| Set default namespace | `kubectl config set-context --current --namespace=<ns>` |
| Look up a resource type | `kubectl api-resources` |
| Read field docs | `kubectl explain <type>.<field> [--recursive]` |
| List objects | `kubectl get <type> [-n ns \| -A] [-l sel] [-o wide]` |
| Full object | `kubectl get <type>/<name> -o yaml` |
| Extract a field | `kubectl get <type>/<name> -o jsonpath='{...}'` |
| Explain a problem | `kubectl describe <type>/<name>` |
| Recent warnings | `kubectl events --types=Warning` |
| Preview changes | `kubectl diff -f <file>` |
| Apply manifests | `kubectl apply -f <file\|dir> [--server-side]` |
| Generate YAML | `kubectl create <kind> ... --dry-run=client -o yaml` |
| Change an image | `kubectl set image deploy/<name> <container>=<image>` |
| Watch a rollout | `kubectl rollout status deploy/<name>` |
| Roll back | `kubectl rollout undo deploy/<name> [--to-revision=N]` |
| Restart an app | `kubectl rollout restart deploy/<name>` |
| Scale | `kubectl scale deploy/<name> --replicas=N` |
| Wait in scripts | `kubectl wait --for=condition=<cond> <type>/<name> --timeout=<t>` |
| Logs | `kubectl logs <pod> [-f] [--previous] [-c container]` |
| Shell | `kubectl exec -it <pod> -- sh` |
| Debug without a shell | `kubectl debug -it <pod> --image=busybox --target=<container>` |
| Local access | `kubectl port-forward svc/<name> <local>:<remote>` |
| Copy files | `kubectl cp <pod>:<path> <local>` |
| Resource usage | `kubectl top pods --sort-by=memory` |
| Node maintenance | `kubectl drain <node> --ignore-daemonsets`, then `kubectl uncordon <node>` |
| Permission check | `kubectl auth can-i <verb> <type> [--as=...]` |
| Render kustomize | `kubectl kustomize <dir>` |

## Conclusion

kubectl looks sprawling, but it's a thin client over one consistent REST API, and once that clicks the commands group themselves. `config` decides which API you talk to. `get`, `describe`, `events` and `explain` read it. `apply`, `diff`, `create`, `patch`, `set`, `label` and `delete` change it. `rollout`, `scale` and `wait` manage releases. `logs`, `exec`, `port-forward`, `cp`, `debug` and `top` let you see what the containers are doing. `cordon`, `drain`, `taint` and `auth` handle the cluster around them.

The habits matter more than the flags: know your context before you type, diff before you apply, keep the truth in manifests rather than in `kubectl edit`, restart with `rollout restart`, and when something breaks, go from `get` to `describe` to `events` to `logs --previous` before reaching for anything forceful. With those in place, and `-o jsonpath` or `jq` to shape the output, the handful of commands above covers almost everything you need to run applications on Kubernetes.

## Sources

- [kubectl reference documentation](https://kubernetes.io/docs/reference/kubectl/)
- [kubectl Quick Reference](https://kubernetes.io/docs/reference/kubectl/quick-reference/)
- [JSONPath Support in kubectl](https://kubernetes.io/docs/reference/kubectl/jsonpath/)
- [Organizing Cluster Access Using kubeconfig Files](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/)
- [Server-Side Apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/)
- [Debug Running Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/)
- [Safely Drain a Node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)
- [Version Skew Policy](https://kubernetes.io/releases/version-skew-policy/)
- [Krew, the kubectl plugin manager](https://krew.sigs.k8s.io/)
