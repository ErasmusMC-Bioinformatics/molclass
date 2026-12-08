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

from .source_result import Source, SourceURL

class BoostDM(Source):
    def is_link(self) -> bool:
        return True

    def set_entries(self):
        self.entries = {
            ("gene",): self.gene,
        }

    async def gene(self):
        """
        Simply add a URL to the gene
        """
        gene = self.variant["gene"]

        url = f"https://www.intogen.org/boostdm/search?gene={gene}"
        self.html_links["main"] = SourceURL(f"{gene}", url)

    def get_name(self):
        return "BoostDM"