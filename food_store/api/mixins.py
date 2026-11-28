class OwnershipCheckMixin:
    """Миксин для проверки владения объектом текущим пользователем.
    """

    def get_owned_object(self, model, lookup_field='pk', owner_field='user'):
        """
        Получает объект, принадлежащий текущему пользователю.
        """
        from django.shortcuts import get_object_or_404

        queryset = model.objects.filter(**{owner_field: self.request.user})
        return get_object_or_404(
            queryset,
            **{lookup_field: self.kwargs[lookup_field]}
        )
