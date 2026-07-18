package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.DemandHistory;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;

@Repository
public interface DemandHistoryRepository extends JpaRepository<DemandHistory, Long> {

    List<DemandHistory> findByCommodityId(Long commodityId);

    List<DemandHistory> findByStateId(Long stateId);

    List<DemandHistory> findByDistrictId(Long districtId);

    List<DemandHistory> findByRecordedDate(LocalDate recordedDate);

    List<DemandHistory> findByCommodityIdAndStateId(Long commodityId, Long stateId);

}