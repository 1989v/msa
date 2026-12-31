package com.kgd.ranking

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import org.flywaydb.core.api.migration.Context
import rankingdb.migration.V12__cafe_drink_group_brand_named_lines
import java.sql.DriverManager

class CafeDrinkGroupMigrationTest : BehaviorSpec({
    Given("분류 규칙이 늘기 전에 저장된 음료") {
        Then("원천 표는 전부 다시 분류하고, 보정 표는 관리자가 분류를 고른 행만 그대로 둔다") {
            (javaClass.classLoader.getResource("rankingdb/migration/V12__cafe_drink_group_brand_named_lines.class") != null) shouldBe true
            DriverManager.getConnection("jdbc:h2:mem:cafe_group_migration").use { connection ->
                connection.createStatement().use {
                    it.execute("CREATE TABLE cafe_drink (id BIGINT PRIMARY KEY, menu_name VARCHAR(255), drink_group VARCHAR(255))")
                    it.execute("CREATE TABLE cafe_drink_effective (id BIGINT PRIMARY KEY, menu_name VARCHAR(255), drink_group VARCHAR(255), correction_evidence CLOB)")
                    it.execute("INSERT INTO cafe_drink VALUES (1, '믹스커피', '기타'), (2, '식혜(ICED)', '기타'), (3, '메가리카노', '기타'), (4, '아메리카노', '아메리카노'), (5, '이디야 워터', '기타')")
                    it.execute("""INSERT INTO cafe_drink_effective VALUES (1, '믹스커피', '기타', '{}'), (2, '식혜(ICED)', '기타', NULL),
                        (3, '아인슈페너', '라떼', '{"drinkGroup":{"evidenceUrl":"https://example.com","evidenceCheckedAt":"2026-12-01","reason":"공식 분류"}}'),
                        (4, '달고나 커피', '기타', '{"kcal":{"evidenceUrl":"https://example.com","evidenceCheckedAt":"2026-12-01","reason":"공식 수치"}}'),
                        (5, '던카치노 오리지널', '기타', NULL),
                        (6, '자바칩 탐앤치노', '기타', '{"drinkGroup":{"evidenceUrl":"https://example.com","evidenceCheckedAt":"2026-12-01","reason":"공식 분류"}}')""")
                }
                val context = mockk<Context>()
                every { context.connection } returns connection
                V12__cafe_drink_group_brand_named_lines().migrate(context)
                fun groups(table: String) = connection.createStatement().use { statement ->
                    statement.executeQuery("SELECT drink_group FROM $table ORDER BY id").use { result -> buildList { while (result.next()) add(result.getString(1)) } }
                }
                groups("cafe_drink") shouldBe listOf("커피", "전통 음료", "아메리카노", "아메리카노", "기타")
                groups("cafe_drink_effective") shouldBe listOf("커피", "전통 음료", "라떼", "커피", "커피", "기타")
            }
        }
    }
})
