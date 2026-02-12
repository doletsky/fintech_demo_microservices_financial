import logging
from rest_framework import viewsets
from .models import Account
from .serializers import AccountSerializer

logger = logging.getLogger("accounts")


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer

    def perform_create(self, serializer):
        account = serializer.save()
        logger.info("Account created", extra={"account_id": account.id, "name": account.name})

    def perform_update(self, serializer):
        account = serializer.save()
        logger.info("Account updated", extra={"account_id": account.id, "balance": str(account.balance)})
