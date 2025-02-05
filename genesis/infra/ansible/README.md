+----------------------------------+
|        Bootstrap Script          |
| (run_bootstrap.sh on each node)  |
+----------------------------------+
                 |
                 v
+----------------------------------+
|         Base Setup               |
| (playbooks/base_setup.yml)       |
|   - common                       |
|   - firewall                     |
|   - ssh_hardening                |
|   - user_management              |
|   - system_update                |
|   - file_integrity               |
|   - malware_scanner              |
+----------------------------------+
                 |
                 v
+----------------------------------+
|        Install Docker            |
| (playbooks/install_docker.yml)   |
|   - docker_install               |
+----------------------------------+
                 |
                 v
+----------------------------------+
|      Set Up Kubernetes           |
| (playbooks/setup_kubernetes.yml) |
|   - kubernetes_setup             |
+----------------------------------+
                 |
                 v
+----------------------------------+
|      Set Up Monitoring           |
| (playbooks/setup_monitoring.yml) |
|   - monitoring_setup             |
+----------------------------------+
