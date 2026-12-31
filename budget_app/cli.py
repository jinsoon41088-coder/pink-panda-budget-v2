from collections.abc import Iterable
from .models import Transaction
import argparse

from .decorators import handle_errors
from .repository import TransactionRepository
from .repository import CategoryRepository
from .service import BudgetService


def add_help(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="Show help message",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m budget_app",
        description="Pink Panda Budget V2",
        add_help=False,
    )

    add_help(parser)

    parser.add_argument(
        "-data-dir", "--data-dir",
        default="data",
        help="Data directory",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    commands = {
        "add": "Add a transaction",
        "list": "List transactions",
        "search": "Search transactions",
        "summary": "Monthly summary",
        "budget": "Manage monthly budget",
        "category": "Manage categories",
        "update": "Update a transaction",
        "delete": "Delete a transaction",
        "import": "Import CSV file",
        "export": "Export CSV file",
    }

    parsers: dict[str, argparse.ArgumentParser] = {}

    for name, description in commands.items():
        command_parser = subparsers.add_parser(
            name,
            help=description,
            description=description,
            add_help=False,
        )

        add_help(command_parser)

        command_parser.add_argument(
            "-data-dir", "--data-dir",
            default=argparse.SUPPRESS,
        )

        parsers[name] = command_parser

    # LIST
    parsers["list"].add_argument(
        "-limit", "--limit", type=int, default=10
    )

    # SEARCH
    search = parsers["search"]

    search.add_argument("-start", "--start")
    search.add_argument("-end", "--end")
    search.add_argument("-category", "--category")
    search.add_argument(
        "-type", "--type",
        choices=["income", "expense"],
    )
    search.add_argument("-keyword", "--keyword")
    search.add_argument("-tag", "--tag")
    search.add_argument(
        "-limit", "--limit", type=int, default=10
    )

    # SUMMARY
    summary = parsers["summary"]

    summary.add_argument(
        "-month", "--month", required=True
    )
    summary.add_argument(
        "-top", "--top", type=int, default=5
    )

    # BUDGET
    budget = parsers["budget"]

    budget.add_argument(
        "action", choices=["set", "get"]
    )
    budget.add_argument(
        "-month", "--month", required=True
    )
    budget.add_argument(
        "-amount", "--amount", type=int
    )

    # CATEGORY
    category = parsers["category"]

    category.add_argument(
        "action", choices=["add", "list", "remove"]
    )
    category.add_argument("-name", "--name")

    # UPDATE
    update = parsers["update"]

    update.add_argument(
        "-id", "--id", required=True
    )
    update.add_argument("-date", "--date")
    update.add_argument(
        "-type", "--type",
        choices=["income", "expense"],
    )
    update.add_argument(
        "-amount", "--amount", type=int
    )
    update.add_argument("-category", "--category")
    update.add_argument("-memo", "--memo")
    update.add_argument("-tags", "--tags")

    # DELETE
    parsers["delete"].add_argument(
        "-id", "--id", required=True
    )

    # IMPORT
    parsers["import"].add_argument(
        "-file", "--file", required=True
    )

    # EXPORT
    export = parsers["export"]

    export.add_argument(
        "-file", "--file", required=True
    )
    export.add_argument("-month", "--month")
    export.add_argument("-start", "--start")
    export.add_argument("-end", "--end")

    return parser



def print_transactions(
    transactions: Iterable[Transaction],
) -> None:
    count = 0

    for transaction in transactions:
        print("-" * 50)
        print(f"ID: {transaction.id}")
        print(f"Date: {transaction.date}")
        print(f"Type: {transaction.type}")
        print(f"Category: {transaction.category}")
        print(f"Amount: {transaction.amount:,} KRW")
        print(f"Memo: {transaction.memo}")
        print(f"Tags: {', '.join(transaction.tags)}")

        count += 1

    if count == 0:
        print("No transactions found.")
    else:
        print("-" * 50)
        print(f"Total records: {count}")


@handle_errors
def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    repository = TransactionRepository(
        args.data_dir
    )

    service = BudgetService(repository)

    if args.command == "add":
        print("=== ADD TRANSACTION ===")

        transaction_date = input(
            "Date (YYYY-MM-DD): "
        ).strip()

        transaction_type = input(
            "Type (income/expense): "
        ).strip()

        category = input("Category: ").strip()

        amount = int(input("Amount: ").strip())

        memo = input("Memo: ").strip()

        tags = [
            tag.strip()
            for tag in input(
                "Tags (comma separated): "
            ).split(",")
            if tag.strip()
        ]

        transaction = service.add_transaction(
            transaction_date=transaction_date,
            transaction_type=transaction_type,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags,
        )

        print("Transaction added successfully.")
        print_transactions([transaction])

    elif args.command == "list":
        print("=== TRANSACTION LIST ===")

        print_transactions(
            service.list_transactions(
                limit=args.limit
            )
        )

    elif args.command == "search":
        print("=== SEARCH RESULTS ===")

        print_transactions(
            service.search_transactions(
                start_date=args.start,
                end_date=args.end,
                category=args.category,
                transaction_type=args.type,
                keyword=args.keyword,
                tag=args.tag,
                limit=args.limit,
            )
        )

    elif args.command == "summary":
        report = service.monthly_report(
            args.month, args.top
        )

        monthly = report["summary"]
        budget = report["budget"]

        print(f"=== SUMMARY: {args.month} ===")

        if not report["has_transactions"]:
            print("No transactions found.")

        print(f"Income: {monthly['income']:,} KRW")
        print(f"Expense: {monthly['expense']:,} KRW")
        print(f"Balance: {monthly['balance']:,} KRW")
        print(f"Records: {monthly['count']}")

        print("=== TOP CATEGORIES ===")

        if not report["top_categories"]:
            print("No expense categories.")

        for name, amount in report["top_categories"]:
            print(f"{name}: {amount:,} KRW")

        print("=== BUDGET STATUS ===")

        if budget["budget"] is None:
            print("Budget not set.")

        else:
            print(f"Budget: {budget['budget']:,} KRW")
            print(f"Remaining: {budget['remaining']:,} KRW")
            print(f"Usage: {budget['usage_rate']:.1f}%")

            if budget["is_over"]:
                print("WARNING: Budget exceeded!")
                print(
                    f"Over amount: "
                    f"{budget['over_amount']:,} KRW"
                )

            elif budget["status"] == "reached":
                print("Budget limit reached.")

    elif args.command == "budget":
        if args.action == "set":
            if args.amount is None:
                raise ValueError(
                    "Budget amount is required. Use -amount."
                )

            service.set_budget(
                args.month, args.amount
            )

            print("Budget saved successfully.")
            print(f"Month: {args.month}")
            print(f"Budget: {args.amount:,} KRW")

        elif args.action == "get":
            amount = service.get_budget(args.month)

            print(f"Month: {args.month}")

            if amount is None:
                print("Budget not set.")
            else:
                print(f"Budget: {amount:,} KRW")

    elif args.command == "category":
        if args.action in ("add", "remove"):
            if not args.name or not args.name.strip():
                raise ValueError(
                    "Category name is required. Use -name."
                )

        category_repository = CategoryRepository(
            repository.data_dir
        )

        if args.action == "add":
            category_repository.add(args.name)
            print("Category added successfully.")
            print(f"Category: {args.name.strip()}")

        elif args.action == "list":
            categories = (
                category_repository.list_categories()
            )

            print("=== CATEGORY LIST ===")

            for name in categories:
                print(f"- {name}")

            print(f"Total categories: {len(categories)}")

        elif args.action == "remove":
            category_repository.remove(args.name)
            print("Category removed successfully.")
            print(f"Category: {args.name.strip()}")

    elif args.command == "update":
        tags = None

        if args.tags is not None:
            tags = [
                tag.strip()
                for tag in args.tags.split(",")
                if tag.strip()
            ]

        transaction = service.update_transaction(
            transaction_id=args.id,
            transaction_date=args.date,
            transaction_type=args.type,
            amount=args.amount,
            category=args.category,
            memo=args.memo,
            tags=tags,
        )

        print("Transaction updated successfully.")
        print_transactions([transaction])

    elif args.command == "delete":
        transaction = repository.find_by_id(args.id)

        if transaction is None:
            raise ValueError(
                f"Transaction not found: {args.id}"
            )

        print("=== DELETE TRANSACTION ===")
        print_transactions([transaction])

        confirm = input(
            "Delete this transaction? (y/N): "
        ).strip().lower()

        if confirm != "y":
            print("Deletion cancelled.")
            return 0

        service.delete_transaction(args.id)

        print("Transaction deleted successfully.")

    elif args.command == "import":
        result = service.import_csv(args.file)

        print("=== CSV IMPORT RESULT ===")
        print(f"Imported: {result['imported']}")
        print(f"Failed: {result['failed']}")
        print(f"Total: {result['total']}")

        for error in result["errors"]:
            print(error)

        if result["failed"] > 0:
            print("WARNING: Some records were not imported.")
            return 1

    elif args.command == "export":
        count = service.export_csv(
            file_path=args.file,
            month=args.month,
            start_date=args.start,
            end_date=args.end,
        )

        print("CSV exported successfully.")
        print(f"File: {args.file}")
        print(f"Exported records: {count}")


    else:
        print(f"COMMAND: {args.command}")
        print("Command connection pending.")
        return 1

    return 0
