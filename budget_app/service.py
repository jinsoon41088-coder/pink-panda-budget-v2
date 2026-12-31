from tempfile import NamedTemporaryFile
import csv
from pathlib import Path
from collections.abc import Iterator
from heapq import nlargest
from datetime import date
from uuid import uuid4

from .models import Transaction
from .repository import (
    TransactionRepository,
    BudgetRepository,
    CategoryRepository
)


class BudgetService:
    def __init__(
        self, repository: TransactionRepository
    ) -> None:
        self.repository = repository

    def generate_id(self) -> str:
        while True:
            transaction_id = f"TX-{uuid4().hex}"

            if self.repository.find_by_id(transaction_id) is None:
                return transaction_id

    def validate_transaction(
        self,
        transaction_date: str,
        transaction_type: str,
        amount: int,
    ) -> None:
        try:
            parsed_date = date.fromisoformat(transaction_date)

            if parsed_date.isoformat() != transaction_date:
                raise ValueError

        except ValueError:
            raise ValueError(
                "Invalid date. Use YYYY-MM-DD."
            ) from None

        if transaction_type not in ("income", "expense"):
            raise ValueError(
                "Invalid type. Use income or expense."
            )

        if type(amount) is not int or amount <= 0:
            raise ValueError(
                "Invalid amount. Enter a positive integer."
            )


    def validate_budget(
        self,
        month: str,
        amount: int,
    ) -> None:
        if not isinstance(month, str):
            raise ValueError(
                "Invalid month. Use YYYY-MM."
            )

        try:
            parsed_month = date.fromisoformat(
                month + "-01"
            )

            if parsed_month.isoformat()[:7] != month:
                raise ValueError

        except ValueError:
            raise ValueError(
                "Invalid month. Use YYYY-MM."
            ) from None

        if type(amount) is not int or amount <= 0:
            raise ValueError(
                "Invalid budget. Enter a positive integer."
            )


    def set_budget(self, month: str, amount: int) -> None:
        self.validate_budget(month, amount)

        budget_repository = BudgetRepository(
            self.repository.data_dir
        )

        budget_repository.set_budget(month, amount)


    def get_budget(self, month: str) -> int | None:
        self.validate_budget(month, 1)

        budget_repository = BudgetRepository(
            self.repository.data_dir
        )

        return budget_repository.get_budget(month)


    def validate_category(self, category: str) -> None:
        if not isinstance(category, str) or not category.strip():
            raise ValueError(
                "Invalid category. Enter a category name."
            )

        category_repository = CategoryRepository(
            self.repository.data_dir
        )

        if not category_repository.exists(category):
            raise ValueError(
                f"Category not found: {category}. "
                "Use an existing category."
            )


    def add_transaction(
        self,
        transaction_date: str,
        transaction_type: str,
        amount: int,
        category: str,
        memo: str = "",
        tags: list[str] | None = None,
    ) -> Transaction:
        self.validate_transaction(
            transaction_date,
            transaction_type,
            amount,
        )

        self.validate_category(category)

        transaction = Transaction(
            id=self.generate_id(),
            type=transaction_type,
            date=transaction_date,
            amount=amount,
            category=category,
            memo=memo,
            tags=list(tags) if tags is not None else [],
        )

        self.repository.add(transaction)

        return transaction


    def list_transactions(
        self, limit: int = 10
    ) -> Iterator[Transaction]:
        if type(limit) is not int or limit <= 0:
            raise ValueError(
                "Invalid limit. Enter a positive integer."
            )

        transactions = nlargest(
            limit,
            self.repository.iter_transactions(),
            key=lambda transaction: transaction.date,
        )

        yield from transactions


    def search_transactions(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        category: str | None = None,
        transaction_type: str | None = None,
        keyword: str | None = None,
        tag: str | None = None,
        limit: int = 10,
    ) -> Iterator[Transaction]:
        if type(limit) is not int or limit <= 0:
            raise ValueError(
                "Invalid limit. Enter a positive integer."
            )

        for day in (start_date, end_date):
            if day is not None:
                if not isinstance(day, str):
                    raise ValueError(
                        "Invalid date. Use YYYY-MM-DD."
                    )
                self.validate_transaction(day, "expense", 1)

        if start_date and end_date and start_date > end_date:
            raise ValueError(
                "Invalid date range. Check start and end dates."
            )

        if category is not None:
            self.validate_category(category)

        if transaction_type is not None:
            if transaction_type not in ("income", "expense"):
                raise ValueError(
                    "Invalid type. Use income or expense."
                )

        for value in (keyword, tag):
            if value is not None and (
                not isinstance(value, str) or not value.strip()
            ):
                raise ValueError(
                    "Invalid search text. Enter a keyword or tag."
                )

        def matches() -> Iterator[Transaction]:
            for transaction in self.repository.iter_transactions():
                if start_date and transaction.date < start_date:
                    continue

                if end_date and transaction.date > end_date:
                    continue

                if category and transaction.category != category:
                    continue

                if transaction_type and transaction.type != transaction_type:
                    continue

                if keyword and keyword.casefold() not in transaction.memo.casefold():
                    continue

                if tag and tag.casefold() not in [
                    item.casefold() for item in transaction.tags
                ]:
                    continue

                yield transaction

        yield from nlargest(
            limit,
            matches(),
            key=lambda transaction: transaction.date,
        )


    def summary(self, month: str) -> dict[str, int]:
        self.validate_budget(month, 1)

        total_income = 0
        total_expense = 0
        transaction_count = 0

        for transaction in self.repository.iter_transactions():
            if transaction.date[:7] != month:
                continue

            transaction_count += 1

            if transaction.type == "income":
                total_income += transaction.amount

            elif transaction.type == "expense":
                total_expense += transaction.amount

        balance = total_income - total_expense

        return {
            "income": total_income,
            "expense": total_expense,
            "balance": balance,
            "count": transaction_count,
        }


    def category_summary(
        self, month: str, top: int = 5
    ) -> list[tuple[str, int]]:
        self.validate_budget(month, 1)

        if type(top) is not int or top <= 0:
            raise ValueError(
                "Invalid top. Enter a positive integer."
            )

        totals: dict[str, int] = {}

        for transaction in self.repository.iter_transactions():
            if transaction.date[:7] != month:
                continue

            if transaction.type != "expense":
                continue

            category = transaction.category

            totals[category] = (
                totals.get(category, 0)
                + transaction.amount
            )

        ranked = sorted(
            totals.items(),
            key=lambda item: (-item[1], item[0]),
        )

        return ranked[:top]


    def budget_status(
        self, month: str
    ) -> dict[str, int | float | bool | str | None]:
        monthly = self.summary(month)
        expense = monthly["expense"]
        budget = self.get_budget(month)

        if budget is None:
            return {
                "month": month,
                "budget": None,
                "expense": expense,
                "remaining": None,
                "usage_rate": None,
                "over_amount": None,
                "is_over": False,
                "status": "not_set",
            }

        remaining = budget - expense
        usage_rate = expense / budget * 100
        over_amount = max(0, expense - budget)
        is_over = expense > budget

        if is_over:
            status = "exceeded"
        elif expense == budget:
            status = "reached"
        else:
            status = "normal"

        return {
            "month": month,
            "budget": budget,
            "expense": expense,
            "remaining": remaining,
            "usage_rate": round(usage_rate, 2),
            "over_amount": over_amount,
            "is_over": is_over,
            "status": status,
        }


    def monthly_report(
        self, month: str, top: int = 5
    ) -> dict[str, object]:
        monthly = self.summary(month)
        categories = self.category_summary(month, top)
        budget = self.budget_status(month)

        return {
            "month": month,
            "summary": monthly,
            "top_categories": categories,
            "budget": budget,
            "has_transactions": monthly["count"] > 0,
        }


    def update_transaction(
        self,
        transaction_id: str,
        transaction_date: str | None = None,
        transaction_type: str | None = None,
        amount: int | None = None,
        category: str | None = None,
        memo: str | None = None,
        tags: list[str] | None = None,
    ) -> Transaction:
        current = self.repository.find_by_id(transaction_id)

        if current is None:
            raise ValueError(
                f"Transaction not found: {transaction_id}"
            )

        updated = Transaction(
            id=current.id,
            type=current.type if transaction_type is None else transaction_type,
            date=current.date if transaction_date is None else transaction_date,
            amount=current.amount if amount is None else amount,
            category=current.category if category is None else category,
            memo=current.memo if memo is None else memo,
            tags=list(current.tags) if tags is None else tags,
        )

        if not isinstance(updated.date, str):
            raise ValueError("Invalid date. Use YYYY-MM-DD.")

        self.validate_transaction(
            updated.date,
            updated.type,
            updated.amount,
        )

        self.validate_category(updated.category)

        if not isinstance(updated.memo, str):
            raise ValueError("Invalid memo. Enter text.")

        if not isinstance(updated.tags, list) or any(
            not isinstance(tag, str)
            or not tag.strip()
            or "," in tag
            for tag in updated.tags
        ):
            raise ValueError("Invalid tags. Use non-empty tag names without commas.")

        self.repository.update(updated)

        return updated


    def delete_transaction(
        self, transaction_id: str
    ) -> Transaction:
        if not isinstance(transaction_id, str) or not transaction_id.strip():
            raise ValueError(
                "Invalid transaction ID. Enter a valid ID."
            )

        current = self.repository.find_by_id(transaction_id)

        if current is None:
            raise ValueError(
                f"Transaction not found: {transaction_id}"
            )

        self.repository.delete(transaction_id)

        return current


    def import_csv(
        self, file_path: str | Path
    ) -> dict[str, object]:
        source = Path(file_path)

        if not source.is_file():
            raise ValueError(
                f"CSV file not found: {source}"
            )

        if source.resolve() == self.repository.file_path.resolve():
            raise ValueError(
                "Cannot import the active transaction file."
            )

        imported = 0
        failed = 0
        errors: list[str] = []

        with source.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)

            required = {
                "date", "type", "category", "amount"
            }

            if not required.issubset(
                reader.fieldnames or []
            ):
                raise ValueError(
                    "Missing required CSV columns."
                )

            for row in reader:
                try:
                    transaction_date = (
                        row.get("date") or ""
                    ).strip()

                    transaction_type = (
                        row.get("type") or ""
                    ).strip()

                    category = (
                        row.get("category") or ""
                    ).strip()

                    amount = int(
                        row.get("amount") or ""
                    )

                    memo = row.get("memo") or ""

                    tags = [
                        tag.strip()
                        for tag in (row.get("tags") or "").split(",")
                        if tag.strip()
                    ]

                    self.add_transaction(
                        transaction_date,
                        transaction_type,
                        amount,
                        category,
                        memo,
                        tags,
                    )

                    imported += 1

                except ValueError as error:
                    failed += 1
                    errors.append(
                        f"Line {reader.line_num}: {error}"
                    )

        return {
            "imported": imported,
            "failed": failed,
            "total": imported + failed,
            "errors": errors,
        }


    def export_csv(
        self,
        file_path: str | Path,
        month: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> int:
        if month is not None:
            self.validate_budget(month, 1)

            if start_date is not None or end_date is not None:
                raise ValueError(
                    "Use month or date range, not both."
                )

        else:
            if start_date is None or end_date is None:
                raise ValueError(
                    "Enter a month or both start and end dates."
                )

            for day in (start_date, end_date):
                if not isinstance(day, str):
                    raise ValueError("Invalid date.")

                self.validate_transaction(day, "expense", 1)

            if start_date > end_date:
                raise ValueError("Invalid date range.")

        destination = Path(file_path)

        if destination.exists():
            raise ValueError(
                "Export file already exists. Use a new file name."
            )

        destination.parent.mkdir(
            parents=True, exist_ok=True
        )

        fields = [
            "date", "type", "category",
            "amount", "memo", "tags",
        ]

        exported = 0
        temp_path = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8-sig",
                newline="",
                dir=destination.parent,
                delete=False,
            ) as file:
                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file, fieldnames=fields
                )
                writer.writeheader()

                for transaction in self.repository.iter_transactions():
                    if month is not None:
                        if transaction.date[:7] != month:
                            continue
                    else:
                        if not start_date <= transaction.date <= end_date:
                            continue

                    writer.writerow({
                        "date": transaction.date,
                        "type": transaction.type,
                        "category": transaction.category,
                        "amount": transaction.amount,
                        "memo": transaction.memo,
                        "tags": ",".join(transaction.tags),
                    })

                    exported += 1

            temp_path.rename(destination)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return exported
