# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""Shared exception types for command checks."""
from discord.ext import commands


class HandledCheckFailure(commands.CheckFailure):
    """A check failed AND already told the user why (premium required, channel ignored,
    command disabled, ...). The global error handler stays silent for it, so the user does
    not get a second, misleading "You don't have permission" message on top."""

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
