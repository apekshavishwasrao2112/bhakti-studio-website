from django.core.management.base import BaseCommand, CommandError
from django.db import connection


LEGACY_TABLES = ("admin", "bookings", "chat_history")


class Command(BaseCommand):
    help = (
        "Review or explicitly drop the known legacy tables from the previous "
        "application. No tables are changed unless --apply is supplied."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Permanently drop the listed legacy tables found in MySQL.",
        )
        parser.add_argument(
            "--confirm-database",
            help="Required with --apply; must exactly match the configured MySQL database name.",
        )

    def handle(self, *args, **options):
        if connection.vendor != "mysql":
            raise CommandError(
                "Legacy table cleanup is restricted to the configured MySQL database."
            )

        database_name = connection.settings_dict["NAME"]
        existing_tables = set(connection.introspection.table_names())
        legacy_tables = [
            table for table in LEGACY_TABLES if table in existing_tables
        ]

        if options["apply"] and options["confirm_database"] != database_name:
            raise CommandError(
                "No changes made. --confirm-database must exactly match the "
                "configured MySQL database name."
            )

        self.stdout.write(f"Configured MySQL database: {database_name}")
        if not legacy_tables:
            self.stdout.write(self.style.SUCCESS("No listed legacy tables found."))
            return

        with connection.cursor() as cursor:
            for table in legacy_tables:
                cursor.execute(
                    f"SELECT COUNT(*) FROM {connection.ops.quote_name(table)}"
                )
                row_count = cursor.fetchone()[0]
                self.stdout.write(f"Legacy table {table}: {row_count} row(s)")

            if not options["apply"]:
                self.stdout.write(
                    self.style.WARNING(
                        "Dry run only. No tables or rows were changed. Review the "
                        "database name and table counts, then rerun with --apply "
                        "and --confirm-database <exact database name> if approved."
                    )
                )
                return

            placeholders = ", ".join(["%s"] * len(legacy_tables))
            cursor.execute(
                "SELECT TABLE_NAME, CONSTRAINT_NAME, REFERENCED_TABLE_NAME "
                "FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE "
                "WHERE TABLE_SCHEMA = %s "
                f"AND REFERENCED_TABLE_NAME IN ({placeholders})",
                [database_name, *legacy_tables],
            )
            references = cursor.fetchall()
            if references:
                details = ", ".join(
                    f"{table}.{constraint} -> {referenced_table}"
                    for table, constraint, referenced_table in references
                )
                raise CommandError(
                    "No tables were dropped because foreign-key references need "
                    f"manual review: {details}"
                )

            quoted_tables = ", ".join(
                connection.ops.quote_name(table) for table in legacy_tables
            )
            cursor.execute(f"DROP TABLE {quoted_tables}")

        remaining_tables = set(connection.introspection.table_names())
        remaining_legacy_tables = [
            table for table in legacy_tables if table in remaining_tables
        ]
        if remaining_legacy_tables:
            raise CommandError(
                "Cleanup did not remove every requested table: "
                + ", ".join(remaining_legacy_tables)
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Dropped only these legacy tables: " + ", ".join(legacy_tables)
            )
        )
