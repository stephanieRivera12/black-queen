set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd_del_taller
ux_del_taller
mkdir -p taller
printf 'Django==5.1.4\npsycopg[binary]==3.2.3\n' > requirements.txt
cat > manage.py <<'FIN'
import os
import sys

from django.core.management import execute_from_command_line

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "taller.settings")
execute_from_command_line(sys.argv)
FIN
cat > taller/settings.py <<'FIN'
import os

INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "taller",
        "HOST": os.environ.get("DB_HOST", "db"),
    }
}
FIN
cat > docker-compose.yml <<'FIN'
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: taller
FIN
