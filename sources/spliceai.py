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

import urllib.parse

from .source_result import Source, SourceURL

class SpliceAI(Source):
    def is_link(self) -> bool:
        return True

    def set_entries(self):
        self.entries = {
            ("transcript", "cdot"): self.transcript_cdot,
        }

    async def transcript_cdot(self):
        """
        Simply add a URL to the transcript_cdot
        """
        transcript = self.variant["transcript"]
        cdot = self.variant["cdot"]
        query = f"{transcript}:{cdot}"
        enc_query = urllib.parse.quote(query)

        url = f"https://spliceailookup.broadinstitute.org/#variant={enc_query}&hg=37&bc=basic&distance=500&mask=0&ra=0"
        self.html_links["main"] = SourceURL(f"{query}", url)

    def get_name(self):
        return "SpliceAI"