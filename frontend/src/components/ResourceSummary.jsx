import React, { useEffect, useState } from 'react';

const ResourceSummary = () => {
  const [summary, setSummary] = useState({
    ec2_count: 0,
    s3_count: 0,
    rds_count: 0,
    lambda_count: 0
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await fetch('/dashboard/summary');
        const data = await response.json();
        setSummary(data);
      } catch (error) {
        console.error("Error fetching summary:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchSummary();
    // Poll every 30 seconds
    const interval = setInterval(fetchSummary, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="w-64 bg-[#1b232e] border-l border-[#2c3643] flex flex-col h-full p-4">
      <h2 className="text-lg font-bold mb-4 text-gray-200">Live Resources</h2>
      {loading ? (
        <div className="text-sm text-gray-400">Loading...</div>
      ) : (
        <div className="space-y-4">
          <div className="bg-[#232f3e] p-3 rounded border border-[#2c3643]">
            <div className="text-xs text-gray-400">EC2 Instances</div>
            <div className="text-2xl font-bold text-aws-blue">{summary.ec2_count}</div>
          </div>
          <div className="bg-[#232f3e] p-3 rounded border border-[#2c3643]">
            <div className="text-xs text-gray-400">S3 Buckets</div>
            <div className="text-2xl font-bold text-[#FF9900]">{summary.s3_count}</div>
          </div>
          <div className="bg-[#232f3e] p-3 rounded border border-[#2c3643]">
            <div className="text-xs text-gray-400">RDS Databases</div>
            <div className="text-2xl font-bold text-[#527FFF]">{summary.rds_count}</div>
          </div>
          <div className="bg-[#232f3e] p-3 rounded border border-[#2c3643]">
            <div className="text-xs text-gray-400">Lambda Functions</div>
            <div className="text-2xl font-bold text-[#FF9900]">{summary.lambda_count}</div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResourceSummary;
