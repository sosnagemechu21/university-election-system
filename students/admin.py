from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from results.models import VoterRecord

from .models import Campus, EligibleStudent, Student


class VotedFilter(admin.SimpleListFilter):
    title = "has voted"
    parameter_name = "voted"

    def lookups(self, request, model_admin):
        return [("yes", "Yes"), ("no", "No")]

    def queryset(self, request, queryset):
        from nominees.models import Election

        election = Election.current()
        if election is None or self.value() not in ("yes", "no"):
            return queryset
        ids = VoterRecord.objects.filter(election=election).values("student_id")
        if self.value() == "yes":
            return queryset.filter(pk__in=ids)
        return queryset.exclude(pk__in=ids)


@admin.register(Student)
class StudentAdmin(UserAdmin):
    list_display = ["username", "full_name", "program", "department", "campus", "is_verified", "has_voted"]
    list_filter = ["is_verified", VotedFilter, "campus", "program"]
    search_fields = ["username", "full_name", "department"]
    ordering = ["username"]
    actions = ["approve"]
    fieldsets = UserAdmin.fieldsets + (
        ("Student details", {"fields": ("full_name", "program", "department", "campus", "is_verified")}),
    )

    @admin.display(boolean=True, description="Voted")
    def has_voted(self, student):
        from nominees.models import Election

        election = Election.current()
        return bool(election) and VoterRecord.objects.filter(election=election, student=student).exists()

    @admin.action(description="Approve selected students to vote", permissions=["change"])
    def approve(self, request, queryset):
        count = queryset.update(is_verified=True)
        self.message_user(request, f"{count} student(s) approved.")


@admin.register(EligibleStudent)
class EligibleStudentAdmin(admin.ModelAdmin):
    list_display = ["student_id", "full_name", "campus"]
    list_filter = ["campus"]
    search_fields = ["student_id", "full_name"]


admin.site.register(Campus)
