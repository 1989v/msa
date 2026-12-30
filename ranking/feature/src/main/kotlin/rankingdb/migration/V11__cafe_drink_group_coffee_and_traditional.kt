package rankingdb.migration

import com.kgd.ranking.domain.cafe.model.DrinkGroups
import org.flywaydb.core.api.migration.BaseJavaMigration
import org.flywaydb.core.api.migration.Context

/** Recompute stored groups after DrinkGroups learned plain coffee and traditional drink names. */
class V11__cafe_drink_group_coffee_and_traditional : BaseJavaMigration() {
    override fun migrate(context: Context) {
        reclassify(context, "cafe_drink", "")
        // An administrator's group choice is a correction, not a derived value.
        reclassify(context, "cafe_drink_effective", " WHERE correction_evidence IS NULL OR correction_evidence NOT LIKE '%\"drinkGroup\"%'")
    }

    private fun reclassify(context: Context, table: String, where: String) {
        val rows = context.connection.createStatement().use { statement ->
            statement.executeQuery("SELECT id, menu_name, drink_group FROM $table$where").use { result ->
                buildList {
                    while (result.next()) {
                        val group = DrinkGroups.classify(result.getString(2))
                        if (group != result.getString(3)) add(result.getLong(1) to group)
                    }
                }
            }
        }
        context.connection.prepareStatement("UPDATE $table SET drink_group = ? WHERE id = ?").use { statement ->
            rows.forEach { (id, group) -> statement.setString(1, group); statement.setLong(2, id); statement.addBatch() }
            statement.executeBatch()
        }
    }
}
