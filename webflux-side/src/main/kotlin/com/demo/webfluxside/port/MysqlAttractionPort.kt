package com.demo.webfluxside.port

import com.demo.webfluxside.domain.entity.Attraction

interface MysqlAttractionPort {

    fun getAttractions(startMonth: Int, endMonth: Int): List<Attraction>

}
