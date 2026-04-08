import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public requests: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public dump: number = 20;
    public keyword: string = '';
    public statusFilter: string = 'pending';
    public stats: any = { pending: 0, approved: 0, rejected: 0, total: 0 };

    public selectedRequest: any = null;
    public showDetail: boolean = false;
    public adminNote: string = '';
    public approveCategory: string = '';
    public categories: any[] = [];
    public processing: boolean = false;

    public showMap: boolean = true;
    public selectedRequestId: string = '';

    public async ngOnInit() {
        await this.service.init();
        await this.loadStats();
        await this.loadCategories();
        await this.load();
    }

    public async loadStats() {
        let { code, data } = await wiz.call("stats");
        if (code === 200) {
            this.stats = {
                pending: data.pending || 0,
                approved: data.approved || 0,
                rejected: data.rejected || 0,
                total: data.total || 0
            };
        }
        await this.service.render();
    }

    public async loadCategories() {
        let { code, data } = await wiz.call("categories");
        if (code === 200) this.categories = data.rows || [];
    }

    public async load() {
        let { code, data } = await wiz.call("list", {
            status: this.statusFilter,
            page: this.page,
            dump: this.dump,
            keyword: this.keyword
        });
        if (code === 200) {
            this.requests = data.rows || [];
            this.total = data.total || 0;
        }
        await this.service.render();
    }

    public async setFilter(status: string) {
        this.statusFilter = status;
        this.page = 1;
        await this.load();
    }

    public async searchRequests() {
        this.page = 1;
        await this.load();
    }

    public async selectForMap(req: any) {
        this.selectedRequestId = req.id;
        await this.service.render();
    }

    public async onMarkerClick(id: string) {
        this.selectedRequestId = id;
        await this.service.render();
    }

    public async toggleMap() {
        this.showMap = !this.showMap;
        await this.service.render();
    }

    public async openDetail(req: any) {
        this.selectedRequestId = req.id;
        let { code, data } = await wiz.call("detail", { id: req.id });
        if (code === 200) {
            this.selectedRequest = data.data || data;
            this.showDetail = true;
            this.adminNote = '';
            this.approveCategory = this.selectedRequest.category_id || '';
        }
        await this.service.render();
    }

    public async closeDetail() {
        this.showDetail = false;
        this.selectedRequest = null;
        this.adminNote = '';
        await this.service.render();
    }

    public async approve() {
        if (!this.selectedRequest) return;
        this.processing = true;
        await this.service.render();

        let { code, data } = await wiz.call("approve", {
            id: this.selectedRequest.id,
            category_id: this.approveCategory,
            admin_note: this.adminNote
        });

        this.processing = false;
        if (code === 200) {
            await this.service.modal.show({ title: '승인 완료', message: `'${this.selectedRequest.name}' 등록이 승인되었습니다.`, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
            this.showDetail = false;
            this.selectedRequest = null;
            await this.loadStats();
            await this.load();
        } else {
            await this.service.modal.show({ title: '승인 실패', message: data?.message || '승인 처리에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            await this.service.render();
        }
    }

    public async reject() {
        if (!this.selectedRequest) return;
        this.processing = true;
        await this.service.render();

        let { code, data } = await wiz.call("reject", {
            id: this.selectedRequest.id,
            admin_note: this.adminNote
        });

        this.processing = false;
        if (code === 200) {
            await this.service.modal.show({ title: '거절 완료', message: `'${this.selectedRequest.name}' 등록이 거절되었습니다.`, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
            this.showDetail = false;
            this.selectedRequest = null;
            await this.loadStats();
            await this.load();
        } else {
            await this.service.modal.show({ title: '거절 실패', message: data?.message || '거절 처리에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            await this.service.render();
        }
    }

    public async deleteRequest(req: any) {
        let res = await this.service.modal.show({
            title: '삭제 확인',
            message: `'${req.name}' 요청을 삭제하시겠습니까?`,
            action: '삭제',
            status: 'error',
            actionBtn: 'error'
        });
        if (!res) return;

        let { code } = await wiz.call("delete", { id: req.id });
        if (code === 200) {
            await this.loadStats();
            await this.load();
        }
    }

    public async prevPage() {
        if (this.page > 1) {
            this.page--;
            await this.load();
        }
    }

    public async nextPage() {
        if (this.page * this.dump < this.total) {
            this.page++;
            await this.load();
        }
    }

    public getStatusLabel(status: string) {
        const map: any = { pending: '대기중', approved: '승인됨', rejected: '거절됨' };
        return map[status] || status;
    }

    public getStatusColor(status: string) {
        const map: any = {
            pending: 'bg-yellow-100 text-yellow-700',
            approved: 'bg-green-100 text-green-700',
            rejected: 'bg-red-100 text-red-700'
        };
        return map[status] || 'bg-gray-100 text-gray-600';
    }

    public formatDate(dt: string) {
        if (!dt) return '';
        return dt.substring(0, 16).replace('T', ' ');
    }
}
