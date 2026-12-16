from django.apps import apps
from django.test.runner import DiscoverRunner


class RunnerConEsquemaExterno(DiscoverRunner):
    """En produccion las tablas del dominio las crea db/init/02-schema.sql (managed = False).
    En las pruebas se crean desde los modelos para no depender de PostgreSQL."""

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        for modelo in apps.get_models():
            modelo._meta.managed = True
