# VAS-K8s
VAS on Kubernetes

 % curl "http://localhost:1401/send?username=demo&password=demo123&to=923001234567&from=VASLAB&content=Hello+from+Kubernetes"
Success "ef0af988-cc53-498c-b78c-d7271cd74d8e"%

kubectl -n vas logs deploy/fake-smsc -f
2026-12-14 12:58:57,943 fake SMSC listening on port 2775
2026-12-15 07:19:09,959 connection from ('10.244.2.77', 37374)
2026-12-15 07:19:09,960 bind_transceiver from system_id=smppclient1
2026-12-15 07:24:00,932 submit_sm #1 id=0000000001 from=VASLAB to=923001234567 text='Hello from Kubernetes'
