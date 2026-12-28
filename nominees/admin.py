from django import forms
from django.contrib import admin

from .models import Election, Nominee


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ["title", "starts_at", "ends_at"]

    def get_readonly_fields(self, request, obj=None):
        # Dates are locked once the first vote is in.
        return ["starts_at", "ends_at"] if obj and obj.has_votes else []

    def has_delete_permission(self, request, obj=None):
        if obj and obj.has_votes:
            return False
        return super().has_delete_permission(request, obj)


class NomineeForm(forms.ModelForm):
    def clean(self):
        data = super().clean()
        election = data.get("election") or getattr(self.instance, "election", None)
        if not self.instance.pk and election and election.has_votes:
            raise forms.ValidationError("Voting has started, so you cannot add nominees.")
        return data


@admin.register(Nominee)
class NomineeAdmin(admin.ModelAdmin):
    form = NomineeForm
    list_display = ["full_name", "campus", "program", "department", "election"]
    list_filter = ["election", "campus"]
    search_fields = ["full_name"]

    def get_readonly_fields(self, request, obj=None):
        return ["election", "campus", "full_name"] if obj and obj.election.has_votes else []

    def has_delete_permission(self, request, obj=None):
        if obj and obj.election.has_votes:
            return False
        return super().has_delete_permission(request, obj)
