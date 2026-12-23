# Local Development

## pgAdmin

Start PostgreSQL and pgAdmin with:

```powershell
docker compose up -d postgres pgadmin
```

Open the pgAdmin UI at:

```text
http://localhost:5050
```

Login credentials:

```text
Email: admin@rag-lab.local
Password: rag_lab_admin
```

Register the PostgreSQL server in pgAdmin with:

```text
Host: postgres
Port: 5432
Database: rag_engineering_lab
Username: rag_lab
Password: rag_lab_dev
```

From the host machine, this project PostgreSQL instance is exposed on `localhost:5434` because another local PostgreSQL service is using port 5432.

