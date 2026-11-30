---
name: tf-docs-check
description: Sprawdza w dokumentacji Terraform Registry, czy zasób AzureRM obsługuje dany argument, w wersji dostawcy z .terraform.lock.hcl. Użyj, gdy użytkownik pyta, czy argument istnieje, zanim zostanie dodany do kodu .tf, albo gdy validate/plan zgłasza nieznany argument.
---

## Instrukcje

Wejście: typ zasobu AzureRM (np. `azurerm_storage_account`) i nazwa argumentu (np. `min_tls_version`).
Jeśli brakuje któregoś z nich, zapytaj użytkownika.

1. **Wersja dostawcy.** Jeśli istnieje `.terraform.lock.hcl`, odczytaj `version` z bloku
   `provider "registry.terraform.io/hashicorp/azurerm"`. Jeśli pliku lub bloku nie ma albo wersji nie da się odczytać,
   zapamiętaj ten brak: wynik będzie oparty na najnowszej dokumentacji.
2. **Adres dokumentacji.** Zbuduj adres, usuwając prefiks `azurerm_` z nazwy zasobu:
   - znana wersja: `https://registry.terraform.io/providers/hashicorp/azurerm/<wersja>/docs/resources/<zasób_bez_prefiksu>`
   - nieznana wersja: `https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/<zasób_bez_prefiksu>`
3. **Przeglądarka.** Otwórz adres przez Playwright MCP (`browser_navigate`), potem odczytaj stronę
   (`browser_snapshot` lub `browser_find`). Poszukaj argumentu w sekcji Argument Reference.
   Sama obecność w Attributes Reference nie potwierdza obsługi argumentu konfiguracyjnego.
   Odnotuj wersję widoczną na stronie, jeśli jest.
4. **Wynik.** Zwróć dokładnie jeden z trzech:
   - `ZNALEZIONO`: argument jest opisany w sekcji Argument Reference.
   - `NIE ZNALEZIONO W SPRAWDZONEJ WERSJI`: strona się załadowała, ale argumentu nie ma w sekcji Argument Reference.
     Jeśli nazwa występuje wyłącznie w Attributes Reference, wyjaśnij, że opisano eksportowany atrybut, nie argument konfiguracji.
   - `NIE ZWERYFIKOWANO`: strony nie udało się otworzyć lub odczytać (błąd, 404, brak Playwright MCP).
   Nie zgaduj na podstawie pamięci.
5. **Format odpowiedzi** (zwięźle, po polsku):
   - wynik,
   - adres sprawdzonej strony,
   - sprawdzona wersja, jeśli jest widoczna (inaczej: „niewidoczna”),
   - krótkie uzasadnienie.
   Jeśli nie ustalono wersji z lock file, napisz wprost: „Nie ustalono wersji dostawcy, wynik sprawdzony w najnowszej
   dokumentacji.”
6. **Zakończ po sprawdzeniu dokumentacji.** Nie edytuj plików `.tf` ani żadnych innych plików i nie uruchamiaj
   `terraform plan`/`apply`. Decyzję o zmianie kodu podejmuje użytkownik.
