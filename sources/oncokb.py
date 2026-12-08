"""
Copyright (C) 2026 Erasmus MC & Leids Universitair Medisch Centrum

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from jinja2 import Environment, BaseLoader
from pydantic import Field
from pydantic_settings import BaseSettings

from .source_result import Source, SourceURL
from icecream import ic
ic.configureOutput(prefix="debug-", includeContext=True)

TMPL = """
{% for diag_implic in diagnostic_implications %}
    <div class='text-sm' style="color:{{ diag_implic.tumorType.color }}">{{ diag_implic.tumorType.name }}</div>
{% endfor %}
"""

class Secrets(BaseSettings):
    oncokb_api_key: str | None = None

secrets = Secrets()
class OncoKB(Source):
    def set_entries(self):
        self.entries = {
            ("gene", ): self.gene,
            ("gene", "pdot"): self.gene_pdot,
            ("chr", "pos", "alt", "ref"): self.chr_pos_alt_ref,
        }

    def is_complete(self) -> bool:
        if not secrets.oncokb_api_key:
            print("Need ONCOKB_API_KEY env variable for OncoKB")
            return False
        return True

    async def gene(self):
        gene = self.variant["gene"]
        url = f"https://www.oncokb.org/gene/{gene}"

        self.html_links["gene"] = SourceURL("Gene", url)

    async def gene_pdot(self):
        """
        Queries oncokb for the gene:pdot variant, requires the API key
        """
        gene = self.variant["gene"]
        pdot = self.variant["pdot"]
        pdot_short = str(pdot).replace("p.", "")

        # url = f"https://www.oncokb.org/api/private/search/variants/biological?hugoSymbol={gene}"
        url = f"https://www.oncokb.org/api/private/utils/variantAnnotation?hugoSymbol={gene}&referenceGenome=GRCh37&alteration={pdot_short}"

        auth_header = {"Authorization": f"Bearer {secrets.oncokb_api_key}"}
        resp, response_json = await self.async_get_json(url, headers=auth_header)

        if "title" in response_json:
            title = response_json["title"]
            if title == "Unauthorized":
                self.html_text = "API key expired"
                self.complete = True
                self.found = False
                return

        if not response_json["geneExist"]:
            self.found = False
            self.complete = True
            self.html_links = {}
            self.html_text = "Not Found"
        else:
            oncogenic = response_json["oncogenic"]
            if "Unknown" in oncogenic:
                oncogenic = "Unknown/Not Found"
            self.html_text = oncogenic
            self.html_links["gene_pdot"] = SourceURL("Variant", f"https://www.oncokb.org/gene/{gene}/{pdot_short}")
            self.complete = True

    async def chr_pos_alt_ref(self):
        """
        Queries oncokb based on position, requires the API key
        """
        chrom = self.variant["chr"]
        pos = self.variant["pos"]
        ref = self.variant["ref"]
        alt = self.variant["alt"]

        url = f"https://www.oncokb.org/api/v1/annotate/mutations/byGenomicChange?genomicLocation={chrom},{pos},{pos},{ref},{alt}&referenceGenome=GRCh37"
        auth_header = {"Authorization": f"Bearer {secrets.oncokb_api_key}"}
        resp, response_json = await self.async_get_json(url, headers=auth_header)

        if "title" in response_json:
            title = response_json["title"]
            if title == "Unauthorized":
                self.html_text = "API key expired"
                self.complete = True
                self.found = False
                return

        if "query" in response_json:
            query = response_json["query"]

            if "hugoSymbol" in query:
                gene = query["hugoSymbol"]
                if gene:
                    self.new_variant_data["gene"] = gene
                    url = f"https://www.oncokb.org/gene/{query['hugoSymbol']}"
                    self.html_links["main"] = SourceURL("Go", url)

            if "alteration" in query:
                pdot = query["alteration"]
                if pdot:
                    self.new_variant_data["pdot"] = f'p.{pdot}'
            
            if "proteinStart" in query:
                self.new_variant_data["p_start"] = query["proteinStart"]

            if "proteinEnd" in query:
                self.new_variant_data["p_end"] = query["proteinEnd"]

            if "hgvs" in query:
                self.new_variant_data["hgvs_id"] = query["hgvs"]

        template = Environment(loader=BaseLoader()).from_string(TMPL)
        if "diagnosticImplications" in response_json:
            diagnosticImplications = response_json["diagnosticImplications"]

            self.html_text = template.render(diagnostic_implications=diagnosticImplications)

        # self.complete = True

