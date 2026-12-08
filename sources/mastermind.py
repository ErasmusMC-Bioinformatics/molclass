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

class Mastermind(Source):
    def set_entries(self):
        self.entries = {
            ("gene", "pdot"): self.gene_pdot,
        }
    
    async def gene_pdot(self):
        gene = self.variant["gene"]

        pdot = self.variant["pdot"]
        pdot = pdot[2:] # revove 'p.'
        url = f"https://mastermind.genomenon.com/detail?mutation={gene}:{pdot}"
        self.html_links["main"] = SourceURL(f"{gene}:{pdot}", url)