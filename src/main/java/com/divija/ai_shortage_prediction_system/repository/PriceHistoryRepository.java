package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.PriceHistory;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;

@Repository
public interface PriceHistoryRepository extends JpaRepository<PriceHistory, Long> {

    List<PriceHistory> findByCommodityId(Long commodityId);

    List<PriceHistory> findByStateId(Long stateId);

    List<PriceHistory> findByDistrictId(Long districtId);

    List<PriceHistory> findByRecordedDate(LocalDate recordedDate);

    List<PriceHistory> findByCommodityIdAndStateId(Long commodityId, Long stateId);

}