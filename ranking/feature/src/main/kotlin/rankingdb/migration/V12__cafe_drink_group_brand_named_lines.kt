package rankingdb.migration

import org.flywaydb.core.api.migration.BaseJavaMigration
import org.flywaydb.core.api.migration.Context

/** Recompute stored groups after DrinkGroups learned brand-named drink lines; an administrator's group choice stays. */
class V12__cafe_drink_group_brand_named_lines : BaseJavaMigration() {
    override fun migrate(context: Context) = V11__cafe_drink_group_coffee_and_traditional().migrate(context)
}
