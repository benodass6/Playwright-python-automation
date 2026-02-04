import pytest

from Pmt_playwright.utils.helpers import safe_allure_step, log_message
from Pmt_playwright.utils.config import (
    BASE_URL,
    GLOBAL_USER_EMAIL,
    GLOBAL_USER_PASSWORD,
)
from Pmt_playwright.pages.login_page import LoginPage
from Pmt_playwright.pages.dashboard_page import DashboardPage


@pytest.mark.ui
def test_global_dashboard_flow(page):

    errors = []

    login = LoginPage(page)
    dashboard = DashboardPage(page)

    # -----------------------------
    # LOGIN FLOW
    # -----------------------------
    safe_allure_step(
        "Navigate to login page",
        errors,
        lambda: login.goto_login_page(BASE_URL),
    )

    safe_allure_step(
        "Log in as Global user",
        errors,
        lambda: login.login_global_user(GLOBAL_USER_EMAIL, GLOBAL_USER_PASSWORD),
    )

    # -----------------------------
    # MAIN DASHBOARD
    # -----------------------------
    safe_allure_step(
        "Verify main dashboard loaded",
        errors,
        lambda: dashboard.verify_main_dashboard_loaded(),
    )

    safe_allure_step(
        "Validate Hit Rate non-zero",
        errors,
        lambda: dashboard.validate_hit_rate_non_zero(errors),
    )

    safe_allure_step(
        "Validate Top Distributors",
        errors,
        lambda: dashboard.validate_top_distributors(errors),
    )

    safe_allure_step(
        "Validate Top DSR listing",
        errors,
        lambda: dashboard.validate_top_dsr(errors),
    )

    safe_allure_step(
        "Validate previous month data",
        errors,
        lambda: dashboard.validate_previous_month(errors),
    )

    safe_allure_step(
        "Validate Pipeline Size digit limits",
        errors,
        lambda: dashboard.validate_pipeline_size_limit(errors),
    )

    safe_allure_step(
        "Validate OPCYI equals WON impact",
        errors,
        lambda: dashboard.validate_opcyi_vs_won(errors),
    )

    safe_allure_step(
        "Validate Annual Target matches Pipeline Target 2025",
        errors,
        lambda: dashboard.validate_annual_vs_pipeline_target(errors),
    )

    # -----------------------------
    # DASHBOARDS UNDER REPORTS
    # -----------------------------
    safe_allure_step(
        "Validate dashboards data load (Pipeline, X-Sell, SPANCOP, Movement)",
        errors,
        lambda: dashboard.validate_other_dashboards(),
    )

    # -----------------------------
    # SECTOR vs PRODUCT SPLIT
    # -----------------------------
    safe_allure_step(
        "Compare Sector Split vs Product Split",
        errors,
        lambda: dashboard.compare_sector_product_split(errors),
    )

    # -----------------------------
    # REGION / CLUSTER / COUNTRY - MAIN DASHBOARD
    # -----------------------------
    context = {
        "region_main": None,
        "cluster_main": None,
        "country_main": None,
        "region_view": None,
        "cluster_view": None,
        "country_view": None,
    }

    def step_region_main():
        context["region_main"] = dashboard.get_region_annual_main()

    def step_cluster_main():
        context["cluster_main"] = dashboard.get_cluster_annual_main()

    def step_country_main():
        context["country_main"] = dashboard.get_country_annual_main()

    safe_allure_step(
        "Main Dashboard - Region Level Annual Target",
        errors,
        step_region_main,
    )

    safe_allure_step(
        "Main Dashboard - Cluster Level Annual Target",
        errors,
        step_cluster_main,
    )

    safe_allure_step(
        "Main Dashboard - Country Level Annual Target",
        errors,
        step_country_main,
    )

    # -----------------------------
    # REGION / CLUSTER / COUNTRY - DASHBOARD VIEW
    # -----------------------------
    def step_region_view():
        context["region_view"] = dashboard.get_region_dashboard_view()

    def step_cluster_view():
        context["cluster_view"] = dashboard.get_cluster_dashboard_view()

    def step_country_view():
        context["country_view"] = dashboard.get_country_dashboard_view()

    safe_allure_step(
        "Dashboard View - Region Level Annual Target",
        errors,
        step_region_view,
    )

    safe_allure_step(
        "Compare Region Level Annual Target (Main vs Dashboard View)",
        errors,
        lambda: compare_targets(
            "Region",
            context["region_main"],
            context["region_view"],
            errors,
        ),
    )

    safe_allure_step(
        "Dashboard View - Cluster Level Annual Target",
        errors,
        step_cluster_view,
    )

    safe_allure_step(
        "Compare Cluster Level Annual Target (Main vs Dashboard View)",
        errors,
        lambda: compare_targets(
            "Cluster",
            context["cluster_main"],
            context["cluster_view"],
            errors,
        ),
    )

    safe_allure_step(
        "Dashboard View - Country Level Annual Target",
        errors,
        step_country_view,
    )

    safe_allure_step(
        "Compare Country Level Annual Target (Main vs Dashboard View)",
        errors,
        lambda: compare_targets(
            "Country",
            context["country_main"],
            context["country_view"],
            errors,
        ),
    )

    # -----------------------------
    # FINAL ASSERT
    # -----------------------------
    if errors:
        log_message("❌ Test completed with failures.", level="FAIL")
        pytest.fail(" | ".join(errors))
    else:
        log_message("✅ All validations completed successfully.", level="PASS")


# ---------------------------------------------------------
# COMPARISON HELPER
# ---------------------------------------------------------
def compare_targets(level_name: str, main_val: str, view_val: str, errors: list):
    if main_val is None or view_val is None:
        msg = f"❌ Cannot compare {level_name} level targets: Main={main_val}, Dashboard={view_val}"
        log_message(msg, level="FAIL")
        errors.append(msg)
        return

    if main_val == view_val:
        log_message(
            f"✔ MATCHED: {level_name} (Main={main_val}) == (Dashboard={view_val})",
            level="PASS",
        )
    else:
        msg = f"❌ MISMATCH: {level_name} Main={main_val} | Dashboard={view_val}"
        log_message(msg, level="FAIL")
        errors.append(msg)
