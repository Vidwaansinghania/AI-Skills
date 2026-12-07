"""Settings a finance team would tune. The command line can override the thresholds for one run."""

# A line is flagged for commentary when BOTH of these are true...
MIN_VARIANCE_DOLLARS = 25_000
MIN_VARIANCE_PCT = 5.0
# ...or when the dollar variance alone is at least this large.
ALWAYS_FLAG_DOLLARS = 100_000

# The exact sentence a draft must use when no budget owner has explained the variance.
DRIVER_PENDING = "Driver not yet confirmed with the budget owner."
