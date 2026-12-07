package com.kgd.ranking.infrastructure.persistence.repository

import com.kgd.ranking.application.cafe.dto.CafeDrinkResponse
import com.kgd.ranking.application.cafe.dto.CafeMilkOptions
import tools.jackson.core.type.TypeReference
import tools.jackson.databind.json.JsonMapper
import java.math.BigDecimal

/** One classpath manifest, read once; unknown source/serving tuples never inherit evidence. */
internal object CafeMilkEvidence {
    data class Recipe(val drinkKey: String, val temperature: String?, val sizeLabel: String?, val volumeMl: BigDecimal?,
        val lactoseFreeRecipeKey: String? = null, val oatRecipeKey: String? = null,
        val strict: Boolean = false, val kcal: BigDecimal? = null, val sugarG: BigDecimal? = null,
        val caffeineMg: BigDecimal? = null, val caffeineStatus: String? = null)
    data class Product(val brandSlug: String, val sourceUrl: String, val checkedAt: String, val status: String,
        val options: List<String>, val nativeMilk: String? = null, val recipes: List<Recipe>)
    val products: List<Product> by lazy {
        CafeMilkEvidence::class.java.getResourceAsStream("/ranking/cafe/milk-options.json").use { stream ->
            requireNotNull(stream) { "Missing milk evidence manifest" }
            JsonMapper.builder().findAndAddModules().build().readValue(stream, object : TypeReference<List<Product>>() {})
        }
    }
    fun annotate(row: CafeDrinkResponse, evidence: List<Product> = products): CafeDrinkResponse {
        fun same(a: BigDecimal?, b: BigDecimal?) = if (a == null || b == null) a == b else a.compareTo(b) == 0
        val match = evidence.asSequence().filter { it.brandSlug == row.brandSlug && it.sourceUrl == row.sourceUrl }
            .flatMap { product -> product.recipes.asSequence().map { recipe -> product to recipe } }
            .firstOrNull { (_, recipe) -> recipe.drinkKey == row.drinkKey && recipe.temperature == row.temperature && recipe.sizeLabel == row.sizeLabel && same(recipe.volumeMl, row.volumeMl) &&
                (!recipe.strict || (same(row.kcal, recipe.kcal) && same(row.sugarG, recipe.sugarG) && same(row.caffeineMg, recipe.caffeineMg) && row.caffeineStatus.name == recipe.caffeineStatus)) } ?: return row
        val (product, recipe) = match
        return row.copy(milkOptions = CafeMilkOptions(product.status, product.options, product.sourceUrl, product.checkedAt,
            product.nativeMilk, recipe.lactoseFreeRecipeKey, recipe.oatRecipeKey))
    }
}
