from datetime import datetime, timedelta
from itertools import count
from unicodedata import name
from xml.parsers.expat import errors

from Pmt_playwright.utils.helpers import (
    log_message,
    capture_and_attach,
    record_result,
)
from .base_page import BasePage


class DashboardPage(BasePage):

    # -----------------------------
    # MAIN DASHBOARD LOAD
    # -----------------------------
    def verify_main_dashboard_loaded(self):
        xpath = "(//span[normalize-space(text())='Sales & Pipeline Dashboard'])[1]"
        self.wait_for(xpath, timeout=180000)
        capture_and_attach(
            self.page,
            "1_sales_pipeline_dashboard.png",
            "Sales & Pipeline Dashboard",
            full_page=True,
        )
        log_message("✅ Global user dashboard loaded successfully.")

    # -----------------------------
    # HIT RATE
    # -----------------------------
    def validate_hit_rate_non_zero(self, errors):
        locator = "//div[contains(@class,'hit_rate_per')]//span[contains(@class,'ng-binding')]"
        hit_rate = self.page.locator(locator)
        hit_rate.wait_for(timeout=15000)
        value = hit_rate.inner_text().strip()
        log_message(f"👉 Hit Rate displayed on UI: = {value}")
        hit_rate_value = int(value.replace("%", ""))
        record_result(
            hit_rate_value != 0,
            "✅ Hit Rate is non-zero.",
            f"❌ Hit Rate is ZERO! Found: {value}",
            errors,
        )

    # -----------------------------
    # TOP DISTRIBUTORS
    # -----------------------------
    def validate_top_distributors(self, errors):
        table_rows = "//label[normalize-space()='Top Distributors']/ancestor::md-card//tbody/tr"
        self.wait_for(table_rows, timeout=60000)

        dist_locator = "//label[normalize-space()='Top Distributors']/ancestor::md-card//tbody/tr/td[1]"
        dist_names = self.page.locator(dist_locator).all_inner_texts()
        log_message(f"Top Distributors: {dist_names}")

        for name in dist_names:
            record_result(
                "demo" not in name.lower(),
                f"✅ Distributor '{name}' valid.",
                f"❌ Demo distributor found: {name}",
                errors,
            )

        dist_card = self.page.locator("//label[normalize-space()='Top Distributors']/ancestor::md-card")
        capture_and_attach(
            dist_card,
            "2_Top_Distributors.png",
            "Top Distributors",
            full_page=False,
        )

    # -----------------------------
    # TOP DSRs
    # -----------------------------
    def validate_top_dsr(self, errors):
        table_rows = "//label[normalize-space()='Top DSRs']/ancestor::md-card//tbody/tr"
        self.wait_for(table_rows, timeout=60000)

        dsr_locator = "//label[normalize-space()='Top DSRs']/ancestor::md-card//tbody/tr/td[1]"
        dsr_names = self.page.locator(dsr_locator).all_inner_texts()
        log_message(f"Top DSRs: {dsr_names}")

        for name in dsr_names:
            record_result(
                "demo" not in name.lower(),
                f"✅ DSR '{name}' valid.",
                f"❌ Demo DSR found: {name}",
                errors,
            )

        dsr_card = self.page.locator("//label[normalize-space()='Top DSRs']/ancestor::md-card")
        capture_and_attach(
            dsr_card,
            "3_Top_DSRs.png",
            "Top DSRs",
            full_page=False,
        )

    # -----------------------------
    # PREVIOUS MONTH
    # -----------------------------
    def validate_previous_month(self, errors):
        today = datetime.today()
        first_day_this_month = today.replace(day=1)
        previous_month_last_day = first_day_this_month - timedelta(days=1)

        expected_month_name = previous_month_last_day.strftime("%B")
        expected_year = previous_month_last_day.strftime("%Y")
        expected_text = f"{expected_month_name} - {expected_year}"
        log_message(f"Expected Previous Month: {expected_text}")

        month_ui = self.page.locator("(//*[local-name()='text' and contains(., '-')])[1]")
        month_ui.wait_for()
        ui_text = month_ui.text_content().strip()
        log_message(f"Previous Month From UI: {ui_text}")

        record_result(
            ui_text == expected_text,
            f"✅ Previous month displayed correctly: {ui_text}",
            f"❌ Expected {expected_text} but found {ui_text}",
            errors,
        )

    # -----------------------------
    # PIPELINE SIZE LIMIT
    # -----------------------------
    def validate_pipeline_size_limit(self, errors):
        log_message("--- Pipeline Size Validation ---")

        pipeline_kl_xpath = "(//div[@class='ng-scope layout-align-space-between-stretch layout-column flex-30']//p[contains(@class,'kpi_charts_value1')])[1]"
        pipeline_hash_xpath = "(//div[@class='ng-scope layout-align-space-between-stretch layout-column flex-30']//p[contains(@class,'kpi_charts_value2')])[1]"
        pipeline_cyi_xpath = "(//div[@class='ng-scope layout-align-space-between-stretch layout-column flex-30']//p[contains(@class,'kpi_charts_value1')])[2]"

        pipeline_kl = self.page.locator(pipeline_kl_xpath).inner_text().strip()
        pipeline_hash = self.page.locator(pipeline_hash_xpath).inner_text().strip()
        pipeline_cyi = self.page.locator(pipeline_cyi_xpath).inner_text().strip()

        log_message(f"Pipeline Size (KL): {pipeline_kl}")
        log_message(f"Pipeline Size (#): {pipeline_hash}")
        log_message(f"Pipeline Size CYI (KL): {pipeline_cyi}")

        def clean_number(value: str) -> int:
            return int(value.replace(",", ""))

        values = [
            ("Pipeline Size (KL)", clean_number(pipeline_kl)),
            ("Pipeline Size (#)", clean_number(pipeline_hash)),
            ("Pipeline Size CYI (KL)", clean_number(pipeline_cyi)),
        ]

        for label, val in values:
            record_result(
                val <= 9_999_999,
                f"✅ {label} is within 7-digit limit.",
                f"❌ {label} exceeds 7 digits: {val:,}",
                errors,
            )

    # -----------------------------
    # OPCYI vs WON
    # -----------------------------
    def validate_opcyi_vs_won(self, errors):
        op_cyi_xpath = "(//div[@class='bar-inner-new spancop_data'])[4]"
        self.wait_for(op_cyi_xpath, timeout=15000)
        op_cyi_raw = self.page.locator(op_cyi_xpath).get_attribute("data-volume")
        op_cyi_clean = int(op_cyi_raw.replace(",", "").replace("KL", "").replace("\xa0", ""))
        log_message(f"OP CYI = {op_cyi_clean}")

        won_xpath = "(//div[contains(.,'Current Year Impact')]/following::p[contains(@class,'kpi_charts_value1')])[1]"
        self.wait_for(won_xpath, timeout=15000)
        won_raw = self.page.locator(won_xpath).text_content().strip()
        won_clean = int(won_raw.replace(",", "").replace("KL", "").replace("\xa0", ""))
        log_message(f"WON Current Year Impact = {won_clean}")

        record_result(
            op_cyi_clean == won_clean,
            f"✅ Validation Passed: OP CYI = WON Current Year Impact = {won_clean}",
            f"❌ Validation Failed: OP CYI ({op_cyi_clean}) != WON Current Year Impact ({won_clean})",
            errors,
        )

    # -----------------------------
    # ANNUAL vs PIPELINE TARGET 2025
    # -----------------------------
    def validate_annual_vs_pipeline_target(self, errors):
        annual_xpath = "(//p[text()='Annual']/following::p[text()='Target'][1]/ancestor::div[contains(@class,'widget-content')]//p[contains(@class,'kpi_charts_value1')])[1]"
        self.wait_for(annual_xpath, timeout=15000)
        annual_val = self.page.locator(annual_xpath).inner_text().strip()
        log_message(f"Annual Target (Dashboard) = {annual_val}")

        self.page.get_by_role("link", name="Pipeline Sufficiency").click()
        target_xpath = "(//tr[td[contains(normalize-space(),'Target 2025')]]//td[contains(@class,'column_split_padding')])[2]"
        self.wait_for(target_xpath, timeout=200000)
        self.wait_for(".fusioncharts-datalabels text", timeout=180000)
        self.page.wait_for_timeout(10000)

        capture_and_attach(
            self.page,
            "4_pipeline_sufficiency_loaded.png",
            "Pipeline Sufficiency",
            full_page=True,
        )

        target_value = self.page.locator(target_xpath).inner_text().strip()
        log_message(f"Target 2025 (Pipeline Sufficiency) = {target_value}")

        def clean_value(val: str):
            cleaned = val.replace(",", "").replace("KL", "").replace(" ", "").replace("\xa0", "")
            return int(cleaned) if cleaned.isdigit() else None

        annual_clean = clean_value(annual_val)
        target_clean = clean_value(target_value)

        record_result(
            annual_clean == target_clean,
            "✅ Annual Target matches Pipeline Target 2025",
            f"❌ Mismatch! Dashboard Annual Target={annual_clean}, Pipeline Target 2025={target_clean}",
            errors,
        )

    # -----------------------------
    # OTHER DASHBOARDS (Reports menu)
    # -----------------------------
    def validate_other_dashboards(self):
        # This matches your original logic: click "Reports" first
        self.page.get_by_role("button", name="Reports").click()

        # Pipeline Dashboard
        self.page.get_by_role("link", name="Pipeline Dashboard badge {\"").click()
        self.wait_for(".fusioncharts-datalabels text", timeout=180000)
        self.page.wait_for_timeout(60000)
        capture_and_attach(
            self.page,
            "5_pipeline_Dashboard.png",
            "Pipeline Dashboard",
            full_page=True,
        )

        # X-Sell Dashboard
        self.page.get_by_role("link", name="X-Sell Dashboard badge {\"svg").click()
        self.wait_for(".fusioncharts-datalabels text", timeout=180000)
        self.page.wait_for_timeout(100000)
        capture_and_attach(
            self.page,
            "6_Xshell Dashboard.png",
            "X-Sell Dashboard",
            full_page=True,
        )

        # SPANCOP Dashboard
        self.page.get_by_role("link", name="SPANCOP Dashboard").click()
        self.wait_for(".fusioncharts-datalabels text", timeout=200000)
        self.page.wait_for_timeout(50000)
        capture_and_attach(
            self.page,
            "7_SPANCOP Dashboard.png",
            "SPANCOP Dashboard",
            full_page=True,
        )

        # SPANCOP Movement Dashboard
        self.page.get_by_role("link", name="SPANCOP Movement Dashboard").click()
        self.wait_for(".fusioncharts-datalabels text", timeout=180000)
        self.page.wait_for_timeout(40000)
        capture_and_attach(
            self.page,
            "8_SPANCOP Movement Dashboard.png",
            "SPANCOP Movement Dashboard",
            full_page=True,
        )

    # -----------------------------
    # SECTOR vs PRODUCT SPLIT
    # -----------------------------
    def compare_sector_product_split(self, errors):
        # Sector Split
        self.page.get_by_role("button", name="Sector Split").click()
        self.page.wait_for_timeout(3000)
        self.page.locator(
            "//tri-menu-item[@class='ng-isolate-scope']//ul[@class='drop-down-list ng-scope']"
            "//tri-menu-item[@class='ng-isolate-scope']//span[normalize-space()='Old Report']"
        ).click()
        self.page.wait_for_timeout(20000)

        sector_xpath = "//td[@id='sector_col2']"
        self.wait_for(sector_xpath, timeout=60000)
        sector_val = self.page.locator(sector_xpath).inner_text().strip()
        log_message(f"Sector Volume = {sector_val}")

        capture_and_attach(
            self.page,
            "9_Sector_Split_Old Report.png",
            "Sector Split - Old Report",
            full_page=True,
        )

        # Product Split
        self.page.get_by_role("button", name="Product Split").click()
        self.page.wait_for_timeout(300)
        self.page.locator(
            "//a[@class='md-primary md-raised side-menu-link md-button ng-scope ng-isolate-scope "
            "md-sidebar-theme md-ink-ripple']//span[@class='ng-scope ng-binding'][normalize-space()='Old Report']"
        ).click()
        self.page.wait_for_timeout(20000)

        product_xpath = "(//tbody)[1]//tr[1]/td[2]"
        self.wait_for(product_xpath, timeout=60000)
        product_val = self.page.locator(product_xpath).inner_text().strip()
        log_message(f"Product Volume = {product_val}")

        capture_and_attach(
            self.page,
            "10_Product_Split_Old Report.png",
            "Product Split - Old Report",
            full_page=True,
        )

        record_result(
            sector_val == product_val,
            "✅ Volume matches successfully.",
            f"❌ Mismatch! Sector={sector_val}, Product={product_val}",
            errors,
        )

    # -----------------------------
    # REGION / CLUSTER / COUNTRY
    # -----------------------------
    def get_region_annual_main(self):
        self.page.locator("//h2[normalize-space()='Shell']").click()
        self.wait_for("(//span[normalize-space(text())='Sales & Pipeline Dashboard'])[1]", timeout=180000)

        xpath = "(//p[text()='Annual']/following::p[text()='Target'][1]/ancestor::div[contains(@class,'widget-content')]//p[contains(@class,'kpi_charts_value1')])[1]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Region Level Annual Target = {val}")

        capture_and_attach(
            self.page,
            "01_main_dashboard_region.png",
            "Main Dashboard - Region Level Annual Target",
            full_page=True,
        )
        return val

    def get_cluster_annual_main(self):
        self.page.locator("//button[.//span[normalize-space()='Filters']]").click()
        self.page.locator("//md-select[@name='region_name']").click()
        self.page.locator("//md-option//div[normalize-space(text())='APAC']").click()
        self.page.locator("(//button[.//span[normalize-space()='Search']])[1]").click()
        self.page.wait_for_timeout(20000)

        xpath = "(//p[text()='Annual']/following::p[text()='Target'][1]/ancestor::div[contains(@class,'widget-content')]//p[contains(@class,'kpi_charts_value1')])[1]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Cluster Level Annual Target = {val}")

        capture_and_attach(
            self.page,
            "02_cluster_level_dashboard.png",
            "Main Dashboard - Cluster Level Annual Target",
            full_page=True,
        )
        return val

    def get_country_annual_main(self):
        self.page.locator("//md-select[@name='cluster_name']").click()
        self.page.locator("//md-option//div[normalize-space(text())='AP MDs']").click()
        self.page.locator("(//button[.//span[normalize-space()='Search']])[1]").click()
        self.page.wait_for_timeout(20000)

        xpath = "(//p[text()='Annual']/following::p[text()='Target'][1]/ancestor::div[contains(@class,'widget-content')]//p[contains(@class,'kpi_charts_value1')])[1]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Country Level Annual Target = {val}")

        capture_and_attach(
            self.page,
            "03_country_level_dashboard.png",
            "Main Dashboard - Country Level Annual Target",
            full_page=True,
        )
        return val

    # -----------------------------
    # DASHBOARD VIEW (Region / Cluster / Country)
    # -----------------------------
    def get_region_dashboard_view(self):
        self.page.get_by_role("link", name="Dashboard View").click()
        self.page.wait_for_timeout(20000)

        xpath = "(//tbody//tr[1]//td)[2]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Dashboard View - Region Annual Target = {val}")

        capture_and_attach(
            self.page,
            "04_Dashboard_Region.png",
            "Dashboard View - Region Annual Target",
            full_page=True,
        )
        return val

    def get_cluster_dashboard_view(self):
        self.page.wait_for_selector("(//md-icon[@aria-label='Click to ViewCluster Level'])[1]", timeout=120000).click()
        self.page.wait_for_timeout(10000)

        xpath = "(//tbody//tr[1]//td)[2]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Dashboard View - Cluster Annual Target = {val}")

        capture_and_attach(
            self.page,
            "05_Dashboard_Cluster.png",
            "Dashboard View - Cluster Annual Target",
            full_page=True,
        )
        return val

    def get_country_dashboard_view(self):
        self.page.wait_for_selector("(//md-icon[@aria-label='Click to ViewCountry Level'])[1]", timeout=120000).click()
        self.page.wait_for_timeout(10000)

        xpath = "(//tbody//tr[1]//td)[2]"
        self.wait_for(xpath, timeout=60000)
        val = self.page.locator(xpath).inner_text().strip()
        log_message(f"Dashboard View - Country Annual Target = {val}")

        capture_and_attach(
            self.page,
            "06_Dashboard_Country.png",
            "Dashboard View - Country Annual Target",
            full_page=True,
        )
        return val


    # ====================================================
    # TC20 - Top Customers: Verify View Sources shows only digits
    # ====================================================
    def validate_top_customers_view_sources(self, errors):
        # Open Reports → Top Customers
        self.page.get_by_role("link", name="Top Customers").click()
        self.page.wait_for_timeout(10000)

        # Wait for "View Service" icon
        view_icon_xpath = "//md-icon[@aria-label='View Service']"
        view_icon = self.page.wait_for_selector(view_icon_xpath, timeout=120000)
        view_icon.scroll_into_view_if_needed()
        self.page.wait_for_timeout(3000)

        # Screenshot - Top Customers Page
        capture_and_attach(
            self.page,
            "11_top_customers_view_sources.png",
            "Top Customers - Main Page",
            full_page=True,
        )

        # Click View icon
        view_icon.click()

        # Get first label value from Sustainability dialog
        value_xpath = "(//md-dialog-content//label)[1]"
        locator = self.page.wait_for_selector(value_xpath, timeout=120000)
        value = locator.inner_text().strip()
        log_message(f"Sustainability Product Details Value = {value}")

        # Screenshot dialog
        capture_and_attach(
            self.page,
            "12_top_customers_sustainability_details.png",
            "Top Customers - Sustainability Details",
            full_page=True,
        )

        # Validation → MUST be only digits
        record_result(
            value.isdigit(),
            "✔ Sustainability value contains only digits.",
            f"❌ Expected digits only, but found: {value}",
            errors,
        )
        self.page.locator("//button[@aria-label='Cancel Dialog']").click()  
        
        
    # ====================================================
    # TC21 - Verify that there are no empty sectors in Sector Split
    # ====================================================
    
    def validate_sector_names(self, errors):
    # Open Sector Split → Old Report
        # self.page.get_by_role("button", name="Reports").click()
        self.page.get_by_role("button", name="Sector Split").click()
        self.page.locator(
        "//tri-menu-item[@class='ng-isolate-scope']//ul[@class='drop-down-list ng-scope']"
        "//tri-menu-item[@class='ng-isolate-scope']//span[normalize-space()='Old Report']"
        ).click()
        self.page.wait_for_timeout(30000)

    # Locate sector rows
        sector_cells = self.page.locator("td.sector_split_name")
        count = sector_cells.count()
        log_message(f"Total sectors found: {count}")

        if count == 0:
          errors.append("❌ No sector rows found! Table is empty.")
          return

    # Validate each row
        for i in range(count):
           name = sector_cells.nth(i).inner_text().strip()
           log_message(f"Sector {i+1}: {name}")

           if name in ["", ".", ".."]:
              errors.append(f"❌ Invalid or empty sector name at row {i+1}: '{name}'")

           if len(name) <= 1:
              errors.append(f"❌ Sector name too short at row {i+1}: '{name}'")

    # Screenshot
        capture_and_attach(
           self.page,
            "13_sector_names_validation.png",
            "Sector Names Validation",
        full_page=True,
    )
        


    # ====================================================
    # TC22 -  Verify that there are no empty sectors in Product Split
    # ====================================================
    
    def validate_product_names(self, errors):
    # Open Product Split → Old Report
        #   self.page.get_by_role("button", name="Reports").click()
        self.page.get_by_role("button", name="Product Split").click()
        self.page.locator(
           "//a[@class='md-primary md-raised side-menu-link md-button ng-scope ng-isolate-scope "
           "md-sidebar-theme md-ink-ripple']//span[@class='ng-scope ng-binding'][normalize-space()='Old Report']"
           ).click()
        self.page.wait_for_timeout(30000)

    # Product table rows (column with product names)
        product_cells = self.page.locator("td.sector_split_name")
        count = product_cells.count()
        log_message(f"Total products found: {count}")

        if count == 0:
            errors.append("❌ No product rows found! Product table is empty.")
            return

    # Validate each product name
        for i in range(count):
              name = product_cells.nth(i).inner_text().strip()
              log_message(f"Product {i+1}: {name}")

              if name in ["", ".", ".."]:
                  errors.append(f"❌ Invalid or empty product name at row {i+1}: '{name}'")
              if len(name) <= 1:
                  errors.append(f"❌ Product name too short at row {i+1}: '{name}'")


        capture_and_attach(
             self.page,
             "14_product_names_validation.png",
             "Product Names Validation",
              full_page=True,
     )


# ====================================================
# TC23 - Validate that Campaign Names Are Not Empty
# ====================================================
    def validate_campaign_names(self, errors):

    # Open Campaign Report
        self.page.get_by_role("button", name="Campaign Management").click()
        self.page.wait_for_timeout(5000)
        self.page.get_by_role("link", name="Campaign Report").click()
        
         # ---------- NEW CODE: Clear filter if applied ----------
        self.page.wait_for_timeout(10000)
        clear_btn = "(//button[contains(@class,'clear_filter_new')])[1]"
        self.page.wait_for_selector(clear_btn, timeout=200000)
        self.page.locator(clear_btn).click()
    

    # # Check whether filter is applied (clear button becomes visible)
    #     if clear_btn.is_visible():
    #         log_message("⚠ Filters detected — applying Clear All")
    #         clear_btn.click()
    #         self.page.wait_for_timeout(5000)
    #     else:
    #         log_message("✔ No filters applied — continuing")
            
    # Wait for table rows to load
        row_xpath = "//td[contains(text(),'Local Shell')]/following-sibling::td[1]"
        self.wait_for(row_xpath, timeout=200000)

    # All campaign name cells
        campaign_cells = self.page.locator(row_xpath)
        count = campaign_cells.count()
        log_message(f"Total campaigns found: {count}")

        if count == 0:
           errors.append("❌ No campaigns found! Table is empty.")
           return

    # Validate each campaign name
        for i in range(count):
           name = campaign_cells.nth(i).inner_text().strip()
           log_message(f"Campaign {i+1}: {name}")

           if name in ["", ".", ".."] or len(name) <= 1:
            errors.append(f"❌ Invalid or empty campaign name at row {i+1}: '{name}'")

    # Screenshot
        capture_and_attach(
        self.page,
        "15_campaign_names_validation.png",
        "Campaign Names Validation",
        full_page=True,
     )
        
        
# ====================================================
# TC24 - Verify Usage Report does NOT display Demo Users
# ====================================================
    def validate_usage_report(self, errors):

    # Open Usage Report
        self.page.get_by_role("button", name="Reports").click()
        self.page.get_by_role("link", name="Usage Report").click()
        self.wait_for("//md-icon[@ng-click=\"openPopup($event, 'DSM Usage')\"]", timeout=200000)

    # Screenshot of main Usage Report page
        capture_and_attach(
          self.page,
        "usage_report_main.png",
        "Usage Report - Main Page",
        full_page=True
    )

    # Mapping of usage types and popup names
        usage_list = [
        ("DSM Usage", "dsm_usage_validation.png"),
        ("DSR Usage", "dsr_usage_validation.png"),
        ("DFLTS Usage", "dflts_usage_validation.png"),
        ("Shell Usage", "shell_usage_validation.png"),
    ]

        for usage_name, screenshot_name in usage_list:

           log_message(f"\n========== {usage_name.upper()} ==========")

        # Open popup
           icon_xpath = f"//md-icon[@ng-click=\"openPopup($event, '{usage_name}')\"]"
           self.page.locator(icon_xpath).click()

        # Wait for table rows
           row_xpath = "//tbody//tr/td[1]"
           self.wait_for(row_xpath, timeout=120000)

           rows = self.page.locator(row_xpath)
           count = rows.count()

           log_message(f"Total users found in {usage_name} = {count}")

           if count == 0:
               errors.append(f"❌ No rows found in {usage_name} table!")
            # Close dialog and continue
               self.page.locator("//button[@aria-label='Cancel Dialog']").click()
               continue

        # Check all usernames
           for i in range(count):
                username = rows.nth(i).inner_text().strip()
                log_message(f" → {username}")

                if "demo" in username.lower():
                   errors.append(f"❌ DEMO user found in {usage_name}: {username}")

        # Screenshot for each popup
           capture_and_attach(
            self.page,
            screenshot_name,
            f"{usage_name} Validation",
            full_page=True
        )

        # Close popup
           self.page.locator("//button[@aria-label='Cancel Dialog']").click()
           
           
           
           
           
           
           
           
     # Added comment to test Git commit and push

