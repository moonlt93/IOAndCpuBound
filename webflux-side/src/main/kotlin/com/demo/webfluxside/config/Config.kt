package com.demo.webfluxside.config

import com.zaxxer.hikari.HikariDataSource
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.boot.context.properties.ConfigurationProperties
import org.springframework.boot.jdbc.autoconfigure.DataSourceProperties
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration
import org.springframework.context.annotation.Primary
import org.springframework.jdbc.core.JdbcTemplate
import javax.sql.DataSource

@Configuration
class Config {

    @Primary
    @Bean
    @ConfigurationProperties("spring.datasource.mysql")

    fun mysqlDataSourceProperties(): DataSourceProperties {

        return DataSourceProperties()

    }

    @Primary
    @Bean
    fun mysqlDataSource(

        @Qualifier("mysqlDataSourceProperties")
        properties: DataSourceProperties

    ): DataSource {
        return properties.initializeDataSourceBuilder()
            .type(HikariDataSource::class.java)
            .build()

    }

    @Bean
    fun mysqlJdbcTemplate(
        @Qualifier("mysqlDataSource")
        dataSource: DataSource
    ): JdbcTemplate {
        return JdbcTemplate(dataSource)
    }

    @Bean
    @ConfigurationProperties("spring.datasource.postgres")
    fun postgresDataSourceProperties(): DataSourceProperties {
        return DataSourceProperties()
    }

    @Bean
    fun postgresDataSource(
        @Qualifier("postgresDataSourceProperties")
        properties: DataSourceProperties
    ): DataSource {
        return properties.initializeDataSourceBuilder()
            .type(HikariDataSource::class.java)
            .build()

    }

    @Bean
    fun postgresJdbcTemplate(

        @Qualifier("postgresDataSource")

        dataSource: DataSource

    ): JdbcTemplate {
        return JdbcTemplate(dataSource)
    }
}