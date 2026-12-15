Symptom: CrashLoopBackOff.

Evidence: 
kubectl -n vas logs deploy/jasmin --previous | tail -40
kubectl -n vas describe pod -l app=jasmin | tail -25
Cleaning lock files
Starting interceptord
Starting jasmind
Traceback (most recent call last):
  File "/usr/local/bin/interceptord.py", line 15, in <module>
    from jasmin.interceptor.configs import InterceptorPBConfig
  File "/usr/local/lib/python3.12/site-packages/jasmin/__init__.py", line 33, in <module>
    if len(_r.groups()) == 2 and int(_r.group(2)) == 0:
           ^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'groups'
Traceback (most recent call last):
  File "/usr/local/bin/jasmind.py", line 17, in <module>
    from jasmin.interceptor.configs import InterceptorPBClientConfig
  File "/usr/local/lib/python3.12/site-packages/jasmin/__init__.py", line 33, in <module>
    if len(_r.groups()) == 2 and int(_r.group(2)) == 0:
           ^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'groups'
  Initialized                 True 
  Ready                       False 
  ContainersReady             False 
  PodScheduled                True 
Volumes:
  kube-api-access-26b2s:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   Burstable
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age                   From               Message
  ----     ------     ----                  ----               -------
  Normal   Scheduled  3m10s                 default-scheduler  Successfully assigned vas/jasmin-dfc854c45-6brpg to node02
  Normal   Pulling    3m9s                  kubelet            spec.containers{jasmin}: Pulling image "ghcr.io/hhque/jasmin:0.12-arm64"
  Normal   Pulled     2m30s                 kubelet            spec.containers{jasmin}: Successfully pulled image "ghcr.io/hhque/jasmin:0.12-arm64" in 39.301s (39.301s including waiting). Image size: 135850113 bytes.
  Normal   Created    58s (x5 over 2m30s)   kubelet            spec.containers{jasmin}: Container created
  Normal   Started    58s (x5 over 2m30s)   kubelet            spec.containers{jasmin}: Container started
  Normal   Pulled     58s (x4 over 2m28s)   kubelet            spec.containers{jasmin}: Container image "ghcr.io/hhque/jasmin:0.12-arm64" already present on machine and can be accessed by the pod
  Warning  BackOff    49s (x10 over 2m27s)  kubelet            spec.containers{jasmin}: Back-off restarting failed container jasmin in pod jasmin-dfc854c45-6brpg_vas(21dd6708-c0e7-49a3-9b8f-6b59b2dde81b)




Root cause: Jasmin assumes StatefulSet-style hostnames when running on Kubernetes.
Fix: switched to a StatefulSet.
